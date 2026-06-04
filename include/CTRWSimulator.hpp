#ifndef CTRWSIMULATOR_HPP
#define CTRWSIMULATOR_HPP

#include <vector>
#include <utility>
#include "Parameters.hpp"
#include "RandomGenerator.hpp"
#include "DataWriter.hpp"

namespace ctrw {

/**
 * @brief Clase principal que implementa la simulación CTRW (Continuous Time Random Walk).
 * 
 * Esta clase es el núcleo computacional del proyecto. Implementa:
 * 
 * 1. El algoritmo CTRW para generar trayectorias de partículas:
 *    - Subdifusión: tiempos de espera Pareto + saltos Gaussianos
 *    - Difusión normal: tiempos exponenciales + saltos Gaussianos
 *    - Superdifusión: tiempos exponenciales + saltos de Levy
 * 
 * 2. El método de Monte Carlo:
 *    - Generación de N_trayectorias independientes
 *    - Promediado estadístico sobre el ensamble
 * 
 * 3. Time-gridding (sincronización temporal):
 *    - Creación de una malla temporal fija
 *    - Sincronización de trayectorias mediante retención de orden cero
 *    - (NO se utiliza interpolación lineal porque en CTRW la partícula
 *      está congelada durante el tiempo de espera)
 * 
 * 4. Cálculo del MSD (Desplazamiento Cuadrático Medio):
 *    - Promedio sobre todas las trayectorias
 *    - Error estándar de la media
 * 
 * 5. Optimización de memoria:
 *    - Acumulación online de sumas (no se almacena toda la matriz)
 *    - Solo se guardan las primeras 10 trayectorias para visualización
 */
class CTRWSimulator {
private:
    const Parameters& params_;          ///< Referencia a los parámetros (solo lectura)
    RandomGenerator& rng_;              ///< Referencia al generador de números aleatorios
    std::vector<double> tiempos_muestra_;  ///< Malla temporal fija para sincronización
    double delta_t_muestra_;            ///< Paso de muestreo temporal (por defecto: 1.0)

    /**
     * @brief Inicializa la malla temporal para el time-gridding.
     * 
     * Crea un vector de tiempos uniformemente espaciados desde 0 hasta T_max
     * con paso delta_t_muestra_. Esta malla se utiliza para sincronizar
     * todas las trayectorias a los mismos instantes de tiempo.
     * 
     * Ejemplo: si T_max = 100.0 y delta_t_muestra = 1.0, se genera:
     * [0.0, 1.0, 2.0, ..., 100.0]
     */
    void inicializar_malla_temporal();

    /**
     * @brief Genera una trayectoria completa del CTRW.
     * 
     * Simula una caminata aleatoria desde t=0, x=0 hasta alcanzar T_max
     * o agotar N_pasos. Cada paso consiste en:
     * - Generar un tiempo de espera Δt según el régimen
     * - Generar un salto Δx según el régimen
     * - Actualizar t y x
     * - Almacenar el evento (t, x)
     * 
     * @return Vector de pares (tiempo, posicion) que constituyen la trayectoria
     */
    std::vector<std::pair<double, double>> generar_trayectoria();

    /**
     * @brief Genera un paso individual de la caminata.
     * 
     * Actualiza los valores de t y x según las reglas del régimen seleccionado.
     * La lógica de generación de dt y dx se basa en el enum Regimen:
     * - SUBDIFUSION: dt = Pareto(alpha, t_min), dx = Gaussiana(sigma)
     * - NORMAL: dt = Exponencial(tau), dx = Gaussiana(sigma)
     * - SUPERDIFUSION: dt = Exponencial(tau), dx = Levy(beta, sigma)
     * 
     * @param t Tiempo actual (se actualiza)
     * @param x Posición actual (se actualiza)
     */
    void generar_paso(double& t, double& x);

    /**
     * @brief Sincroniza una trayectoria a la malla temporal fija.
     * 
     * Implementa RETENCIÓN DE ORDEN CERO (zero-order hold), que es
     * físicamente correcta para el modelo CTRW porque la partícula
     * permanece congelada en su posición durante todo el tiempo de espera.
     * 
     * NO se utiliza interpolación lineal porque eso asumiría velocidad
     * constante y cambiaría el exponente α del modelo.
     * 
     * Para cada tiempo t_k en la malla, se encuentra el último evento
     * con tiempo <= t_k y se toma su posición.
     * 
     * @param eventos Vector de pares (tiempo, posicion) de la trayectoria original
     * @return Vector de posiciones sincronizadas en los tiempos de la malla
     */
    std::vector<double> sincronizar_trayectoria(
        const std::vector<std::pair<double, double>>& eventos);

public:
    /**
     * @brief Constructor de la clase CTRWSimulator.
     * 
     * Almacena referencias a los parámetros y al generador aleatorio.
     * 
     * @param params Parámetros de la simulación (referencia constante)
     * @param rng Generador de números aleatorios (referencia)
     */
    CTRWSimulator(const Parameters& params, RandomGenerator& rng);

    /**
     * @brief Ejecuta la simulación completa.
     * 
     * Este método implementa el método de Monte Carlo para generar
     * N_trayectorias independientes. El flujo de ejecución es:
     * 
     * 1. Inicializar la malla temporal
     * 2. Inicializar acumuladores para MSD (suma_x2, suma_x4)
     * 3. Para cada trayectoria j:
     *    a) Generar trayectoria completa
     *    b) Guardar primeras 10 trayectorias en disco (opcional)
     *    c) Sincronizar a la malla temporal
     *    d) Acumular x² y x⁴ (optimización de memoria)
     * 4. Calcular MSD y error estándar
     * 5. Escribir resultados en archivo
     * 
     * Optimización de memoria:
     * - No se almacena la matriz completa de posiciones
     * - Se acumulan sumas online (solo dos vectores de tamaño N_tiempos)
     * - Esto reduce la memoria de O(N_tray × N_tiempos) a O(N_tiempos)
     * 
     * @param writer Objeto DataWriter para guardar resultados
     */
    void ejecutar(DataWriter& writer);
};

} // namespace ctrw

#endif // CTRWSIMULATOR_HPP