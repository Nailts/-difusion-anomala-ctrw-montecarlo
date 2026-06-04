#include "CTRWSimulator.hpp"
#include <cmath>
#include <algorithm>
#include <iostream>

namespace ctrw {

CTRWSimulator::CTRWSimulator(const Parameters& params, RandomGenerator& rng)
    : params_(params)
    , rng_(rng)
    , delta_t_muestra_(1.0)
{
}

void CTRWSimulator::inicializar_malla_temporal() {
    tiempos_muestra_.clear();
    
    double t = 0.0;
    while (t <= params_.get_T_max() + 1e-12) {  // Pequeña tolerancia numérica
        tiempos_muestra_.push_back(t);
        t += delta_t_muestra_;
    }
}

void CTRWSimulator::generar_paso(double& t, double& x) {
    double dt, dx;
    
    // === DEBUG: Verificar régimen (se ejecuta solo una vez) ===
    static bool primera_vez = true;
    if (primera_vez) {
        std::cout << "\n[DEBUG] CTRWSimulator usando régimen = ";
        switch (params_.get_regimen()) {
            case Regimen::SUBDIFUSION: 
                std::cout << "SUBDIFUSION (α = " << params_.get_alpha() << ")" << std::endl;
                break;
            case Regimen::NORMAL: 
                std::cout << "NORMAL (α = 1.0)" << std::endl;
                break;
            case Regimen::SUPERDIFUSION: 
                std::cout << "SUPERDIFUSION (β = " << params_.get_beta() << ")" << std::endl;
                break;
        }
        primera_vez = false;
    }
    // === Fin DEBUG ===
    
    // Generación de paso según régimen
    switch (params_.get_regimen()) {
        case Regimen::SUBDIFUSION:
            dt = rng_.generar_pareto(params_.get_alpha(), params_.get_t_min());
            dx = rng_.generar_gaussiana(params_.get_sigma());
            break;
            
        case Regimen::NORMAL:
            dt = rng_.generar_exponencial(params_.get_tau());
            dx = rng_.generar_gaussiana(params_.get_sigma());
            break;
            
        case Regimen::SUPERDIFUSION:
            dt = rng_.generar_exponencial(params_.get_tau());
            dx = rng_.generar_levy(params_.get_beta(), params_.get_sigma());
            break;
    }
    
    t += dt;
    x += dx;
}

std::vector<std::pair<double, double>> CTRWSimulator::generar_trayectoria() {
    std::vector<std::pair<double, double>> eventos;
    
    double t = 0.0;
    double x = 0.0;
    
    // Estado inicial (t=0, x=0)
    eventos.push_back({t, x});
    
    // Bucle de simulación de la trayectoria
    for (int paso = 0; paso < params_.get_N_pasos(); ++paso) {
        generar_paso(t, x);
        
        // Detener si superamos el tiempo máximo de simulación
        if (t > params_.get_T_max() + 1e-12) {
            break;
        }
        
        eventos.push_back({t, x});
    }
    
    return eventos;
}

std::vector<double> CTRWSimulator::sincronizar_trayectoria(
    const std::vector<std::pair<double, double>>& eventos) {
    
    std::vector<double> posiciones_sinc;
    posiciones_sinc.reserve(tiempos_muestra_.size());
    
    size_t idx = 0;  // Índice del evento actual
    
    for (double t_muestra : tiempos_muestra_) {
        // Avanzar al último evento con tiempo <= t_muestra
        while (idx + 1 < eventos.size() && 
               eventos[idx + 1].first <= t_muestra + 1e-12) {
            ++idx;
        }
        
        // RETENCIÓN DE ORDEN CERO (zero-order hold)
        // Físicamente correcto para CTRW: la partícula está congelada
        // durante el tiempo de espera, por lo que usamos la posición
        // del último evento sin interpolar.
        // 
        // NOTA: NO se utiliza interpolación lineal porque eso asumiría
        // velocidad constante y cambiaría el exponente α del modelo.
        posiciones_sinc.push_back(eventos[idx].second);
    }
    
    return posiciones_sinc;
}

void CTRWSimulator::ejecutar(DataWriter& writer) {
    // 1. Inicializar la malla temporal para time-gridding
    inicializar_malla_temporal();
    
    int N_tiempos = static_cast<int>(tiempos_muestra_.size());
    int N_tray = params_.get_N_trayectorias();
    
    std::cout << "\nIniciando simulacion Monte Carlo..." << std::endl;
    std::cout << "  Trayectorias: " << N_tray << std::endl;
    std::cout << "  Tiempos de muestreo: " << N_tiempos << std::endl;
    std::cout << "  Progreso: " << std::flush;
    
    // 2. Inicializar acumuladores para cálculo online del MSD
    //    Esto es una optimización de memoria: no se almacena la matriz
    //    completa de posiciones, solo se acumulan sumas.
    //    Memoria utilizada: O(N_tiempos) en lugar de O(N_tray × N_tiempos)
    std::vector<double> suma_x2(N_tiempos, 0.0);
    std::vector<double> suma_x4(N_tiempos, 0.0);
    
    // 3. Bucle principal de Monte Carlo (múltiples trayectorias)
    for (int j = 0; j < N_tray; ++j) {
        // Mostrar progreso cada 10% del avance
        if (j % (N_tray / 10) == 0 && j > 0) {
            std::cout << (j * 100 / N_tray) << "%... " << std::flush;
        }
        
        // 3a. Generar una trayectoria completa
        auto eventos = generar_trayectoria();
        
        // 3b. Guardar las primeras 10 trayectorias para visualización
        //     (suficiente para mostrar el comportamiento cualitativo)
        if (j < 10) {
            writer.escribir_trayectoria(j, eventos);
        }
        
        // 3c. Sincronizar la trayectoria a la malla temporal fija
        auto posiciones = sincronizar_trayectoria(eventos);
        
        // 3d. Acumular estadísticas online
        //     x² se acumula para el MSD, x⁴ para calcular la varianza
        for (int k = 0; k < N_tiempos; ++k) {
            double x2 = posiciones[k] * posiciones[k];
            suma_x2[k] += x2;
            suma_x4[k] += x2 * x2;
        }
    }
    
    std::cout << "100%... Completado." << std::endl;
    
    // 4. Calcular MSD y error estándar a partir de las sumas acumuladas
    //    Fórmulas utilizadas:
    //    - MSD[k] = (1/N) * Σ_j x_j²[k]
    //    - Error[k] = sqrt( (1/(N(N-1))) * Σ_j (x_j²[k] - MSD[k])² )
    //    donde N = N_trayectorias
    std::vector<double> msd(N_tiempos, 0.0);
    std::vector<double> error(N_tiempos, 0.0);
    
    double inv_N = 1.0 / N_tray;
    
    for (int k = 0; k < N_tiempos; ++k) {
        msd[k] = suma_x2[k] * inv_N;
        
        // Cálculo de la varianza muestral
        // var = (1/N) * Σ x²² - (MSD)²
        double varianza = (suma_x4[k] * inv_N) - (msd[k] * msd[k]);
        
        // Error estándar de la media = sqrt(var / (N-1))
        // Nota: se usa N-1 para estimador insesgado de la varianza poblacional
        if (N_tray > 1) {
            error[k] = std::sqrt(varianza / (N_tray - 1));
        } else {
            error[k] = 0.0;
        }
    }
    
    // 5. Escribir resultados del MSD en el archivo
    writer.escribir_msd(tiempos_muestra_, msd, error);
    
    std::cout << "\nSimulacion completada exitosamente." << std::endl;
    std::cout << "  MSD calculado en " << N_tiempos << " puntos temporales." << std::endl;
    std::cout << "  Error estadistico estimado: O(1/sqrt(" << N_tray << "))" << std::endl;
}

} // namespace ctrw