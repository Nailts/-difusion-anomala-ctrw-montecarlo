#include "Parameters.hpp"
#include <iostream>
#include <iomanip>

namespace ctrw {

Parameters::Parameters()
    : regimen_(Regimen::SUBDIFUSION)
    , alpha_(0.5)
    , beta_(1.5)
    , t_min_(0.01)
    , sigma_(1.0)
    , tau_(1.0)
    , N_trayectorias_(10000)
    , N_pasos_(1000)
    , T_max_(100.0)
    , seed_(std::random_device{}())
{
}

Parameters::Parameters(Regimen regimen, double alpha, double beta, double t_min,
                       double sigma, double tau, int N_trayectorias, int N_pasos,
                       double T_max, unsigned seed)
    : regimen_(regimen)
    , alpha_(alpha)
    , beta_(beta)
    , t_min_(t_min)
    , sigma_(sigma)
    , tau_(tau)
    , N_trayectorias_(N_trayectorias)
    , N_pasos_(N_pasos)
    , T_max_(T_max)
    , seed_(seed)
{
}

void Parameters::validar() const {
    if (t_min_ <= 0.0) {
        throw std::invalid_argument("Parameters::validar: t_min debe ser > 0");
    }
    if (sigma_ <= 0.0) {
        throw std::invalid_argument("Parameters::validar: sigma debe ser > 0");
    }
    if (tau_ <= 0.0) {
        throw std::invalid_argument("Parameters::validar: tau debe ser > 0");
    }
    if (N_trayectorias_ < 10000) {
        throw std::invalid_argument("Parameters::validar: N_trayectorias debe ser >= 10000");
    }
    if (N_pasos_ <= 0) {
        throw std::invalid_argument("Parameters::validar: N_pasos debe ser > 0");
    }
    if (T_max_ <= 0.0) {
        throw std::invalid_argument("Parameters::validar: T_max debe ser > 0");
    }

    switch (regimen_) {
        case Regimen::SUBDIFUSION:
            if (alpha_ <= 0.0 || alpha_ >= 1.0) {
                throw std::invalid_argument(
                    "Parameters::validar: Para SUBDIFUSION, alpha debe estar en (0,1)");
            }
            break;
        case Regimen::NORMAL:
            // No hay parámetros adicionales que validar
            break;
        case Regimen::SUPERDIFUSION:
            if (beta_ <= 1.0 || beta_ >= 2.0) {
                throw std::invalid_argument(
                    "Parameters::validar: Para SUPERDIFUSION, beta debe estar en (1,2)");
            }
            break;
        default:
            throw std::invalid_argument("Parameters::validar: Regimen desconocido");
    }
}

void Parameters::mostrar() const {
    std::cout << "\n========================================\n";
    std::cout << "       PARAMETROS DE SIMULACION         \n";
    std::cout << "========================================\n";
    
    std::cout << "Regimen: ";
    switch (regimen_) {
        case Regimen::SUBDIFUSION:
            std::cout << "SUBDIFUSION (0 < alpha < 1)\n";
            std::cout << "  alpha: " << alpha_ << "\n";
            break;
        case Regimen::NORMAL:
            std::cout << "DIFUSION NORMAL (alpha = 1)\n";
            break;
        case Regimen::SUPERDIFUSION:
            std::cout << "SUPERDIFUSION (1 < beta < 2)\n";
            std::cout << "  beta: " << beta_ << "\n";
            break;
    }
    
    std::cout << "\nParametros de tiempo:\n";
    std::cout << "  t_min (Pareto): " << t_min_ << " s\n";
    std::cout << "  tau (Exponencial): " << tau_ << " s\n";
    std::cout << "  T_max: " << T_max_ << " s\n";
    
    std::cout << "\nParametros espaciales:\n";
    std::cout << "  sigma (salto Gaussiano): " << sigma_ << " m\n";
    
    std::cout << "\nParametros de simulacion (Monte Carlo):\n";
    std::cout << "  N_trayectorias: " << N_trayectorias_ << "\n";
    std::cout << "  N_pasos: " << N_pasos_ << "\n";
    std::cout << "  Semilla: " << seed_ << "\n";
    std::cout << "========================================\n";
}

} // namespace ctrw