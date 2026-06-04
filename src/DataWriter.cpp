#include "DataWriter.hpp"
#include <iostream>
#include <iomanip>
#include <ctime>

namespace ctrw {

DataWriter::DataWriter(const std::string& ruta, char separador)
    : ruta_(ruta)
    , separador_(separador)
    , abierto_(false)
    , precision_(6)
{
}

DataWriter::~DataWriter() {
    cerrar();
}

bool DataWriter::abrir() {
    if (abierto_) {
        cerrar();
    }
    
    archivo_.open(ruta_);
    if (!archivo_.is_open()) {
        std::cerr << "Error: No se pudo abrir el archivo: " << ruta_ << std::endl;
        return false;
    }
    
    abierto_ = true;
    return true;
}

void DataWriter::cerrar() {
    if (abierto_ && archivo_.is_open()) {
        archivo_.close();
    }
    abierto_ = false;
}

bool DataWriter::esta_abierto() const {
    return abierto_;
}

std::string DataWriter::formatear_numero(double valor) const {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(precision_) << valor;
    return oss.str();
}

void DataWriter::escribir_cabecera(const Parameters& params) {
    if (!abierto_) return;
    
    // Obtener tiempo actual para la cabecera
    std::time_t t = std::time(nullptr);
    std::string tiempo_str = std::ctime(&t);
    // Eliminar el salto de línea del final
    if (!tiempo_str.empty() && tiempo_str.back() == '\n') {
        tiempo_str.pop_back();
    }
    
    archivo_ << "# Simulacion CTRW - Difusion Anomala\n";
    archivo_ << "# Fecha: " << tiempo_str << "\n";
    archivo_ << "#\n";
    
    // Escribir parámetros según el régimen
    switch (params.get_regimen()) {
        case Regimen::SUBDIFUSION:
            archivo_ << "# Regimen: SUBDIFUSION\n";
            archivo_ << "# alpha: " << params.get_alpha() << "\n";
            archivo_ << "# t_min: " << params.get_t_min() << " s\n";
            break;
        case Regimen::NORMAL:
            archivo_ << "# Regimen: DIFUSION NORMAL\n";
            archivo_ << "# tau: " << params.get_tau() << " s\n";
            break;
        case Regimen::SUPERDIFUSION:
            archivo_ << "# Regimen: SUPERDIFUSION\n";
            archivo_ << "# beta: " << params.get_beta() << "\n";
            archivo_ << "# tau: " << params.get_tau() << " s\n";
            break;
    }
    
    archivo_ << "# sigma: " << params.get_sigma() << " m\n";
    archivo_ << "# N_trayectorias: " << params.get_N_trayectorias() << "\n";
    archivo_ << "# N_pasos: " << params.get_N_pasos() << "\n";
    archivo_ << "# T_max: " << params.get_T_max() << " s\n";
    archivo_ << "# Semilla: " << params.get_seed() << "\n";
    archivo_ << "#\n";
    archivo_ << "# Formato: trayectoria_id" << separador_ << "tiempo" << separador_ << "posicion\n";
    
    // Escribir encabezado de columnas (sin # para facilitar lectura en Python)
    archivo_ << "trayectoria_id" << separador_ << "tiempo" << separador_ << "posicion\n";
}

void DataWriter::escribir_punto(int trayectoria_id, double tiempo, double posicion) {
    if (!abierto_) return;
    
    archivo_ << std::fixed << std::setprecision(precision_);
    archivo_ << trayectoria_id << separador_ << tiempo << separador_ << posicion << "\n";
}

void DataWriter::escribir_trayectoria(int trayectoria_id,
                                       const std::vector<std::pair<double, double>>& eventos) {
    for (const auto& evento : eventos) {
        escribir_punto(trayectoria_id, evento.first, evento.second);
    }
    // Añadir línea en blanco entre trayectorias para mejorar legibilidad
    if (abierto_) {
        archivo_ << "\n";
    }
}

void DataWriter::escribir_msd(const std::vector<double>& tiempos,
                               const std::vector<double>& msd,
                               const std::vector<double>& errores) {
    if (!abierto_) return;
    
    // Verificar que los vectores tengan el mismo tamaño
    if (tiempos.size() != msd.size() || tiempos.size() != errores.size()) {
        std::cerr << "Error: Vectores de MSD tienen tamaños inconsistentes" << std::endl;
        return;
    }
    
    // Escribir cabecera específica para MSD
    archivo_ << "\n# ========================================\n";
    archivo_ << "# DESPLAZAMIENTO CUADRATICO MEDIO (MSD)\n";
    archivo_ << "# ========================================\n";
    archivo_ << "# Formato: tiempo" << separador_ << "msd" << separador_ << "error_estandar\n";
    archivo_ << "tiempo" << separador_ << "msd" << separador_ << "error_estandar\n";
    
    archivo_ << std::fixed << std::setprecision(precision_);
    for (size_t i = 0; i < tiempos.size(); ++i) {
        archivo_ << tiempos[i] << separador_
                 << msd[i] << separador_
                 << errores[i] << "\n";
    }
}

void DataWriter::guardar_parametros(const Parameters& params, const std::string& ruta) {
    std::ofstream archivo(ruta);
    if (!archivo.is_open()) {
        std::cerr << "Error: No se pudo guardar parametros en " << ruta << std::endl;
        return;
    }
    
    // Obtener tiempo actual
    std::time_t t = std::time(nullptr);
    std::string tiempo_str = std::ctime(&t);
    if (!tiempo_str.empty() && tiempo_str.back() == '\n') {
        tiempo_str.pop_back();
    }
    
    archivo << "========================================\n";
    archivo << "     PARAMETROS DE LA SIMULACION       \n";
    archivo << "========================================\n";
    archivo << "Fecha: " << tiempo_str << "\n\n";
    
    switch (params.get_regimen()) {
        case Regimen::SUBDIFUSION:
            archivo << "Regimen: SUBDIFUSION\n";
            archivo << "alpha: " << params.get_alpha() << "\n";
            archivo << "t_min: " << params.get_t_min() << " s\n";
            break;
        case Regimen::NORMAL:
            archivo << "Regimen: DIFUSION NORMAL\n";
            archivo << "tau: " << params.get_tau() << " s\n";
            break;
        case Regimen::SUPERDIFUSION:
            archivo << "Regimen: SUPERDIFUSION\n";
            archivo << "beta: " << params.get_beta() << "\n";
            archivo << "tau: " << params.get_tau() << " s\n";
            break;
    }
    
    archivo << "sigma: " << params.get_sigma() << " m\n";
    archivo << "N_trayectorias: " << params.get_N_trayectorias() << "\n";
    archivo << "N_pasos: " << params.get_N_pasos() << "\n";
    archivo << "T_max: " << params.get_T_max() << " s\n";
    archivo << "Semilla: " << params.get_seed() << "\n";
    archivo << "========================================\n";
    
    archivo.close();
}

} // namespace ctrw