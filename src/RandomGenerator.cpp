#include "RandomGenerator.hpp"
#include <cmath>
#include <limits>

namespace ctrw {

RandomGenerator::RandomGenerator(unsigned seed)
    : gen_(seed)
    , dist_uniform_(0.0, 1.0)
    , seed_(seed)
{
}

void RandomGenerator::set_seed(unsigned seed) {
    seed_ = seed;
    gen_.seed(seed);
}

double RandomGenerator::uniform() {
    return dist_uniform_(gen_);
}

double RandomGenerator::generar_pareto(double alpha, double t_min) {
    // Transformada inversa para distribución de Pareto:
    // Δt = t_min * U^(-1/alpha)
    // Prevenimos U = 0 para evitar división por cero
    double U = uniform();
    U = std::max(U, std::numeric_limits<double>::min());
    return t_min * std::pow(U, -1.0 / alpha);
}

double RandomGenerator::generar_exponencial(double tau) {
    // Transformada inversa para distribución exponencial:
    // Δt = -tau * ln(U)
    // Prevenimos U = 0 para evitar log(0) = -infinito
    double U = uniform();
    U = std::max(U, std::numeric_limits<double>::min());
    return -tau * std::log(U);
}

double RandomGenerator::generar_gaussiana(double sigma) {
    // Distribución normal utilizando el generador estándar de C++.
    // La distribución normal estándar tiene media 0 y desviación 1.
    // Multiplicamos por sigma para obtener la desviación deseada.
    std::normal_distribution<double> normal(0.0, sigma);
    return normal(gen_);
}

double RandomGenerator::generar_levy(double beta, double escala) {
    // Algoritmo de Chambers-Mallows-Stuck (CMS) para distribución α-estable
    // simétrica con 1 < beta < 2.
    // 
    // Referencia: Chambers, J. M., Mallows, C. L., & Stuck, B. W. (1976).
    // A method for simulating stable random variables.
    // Journal of the American Statistical Association, 71(354), 340-344.
    
    // Paso 1: Generar θ uniforme en (-π/2, π/2)
    std::uniform_real_distribution<double> angular(-M_PI_2, M_PI_2);
    double theta = angular(gen_);
    
    // Paso 2: Generar W ~ Exponencial(1) (media 1)
    // Utilizamos transformada inversa con una uniforme independiente
    double U = uniform();
    U = std::max(U, std::numeric_limits<double>::min());
    double W = -std::log(U);
    
    // Paso 3: Calcular componentes del algoritmo CMS
    // Componente 1: sin(beta * theta) / (cos(theta))^(1/beta)
    double numerador = std::sin(beta * theta);
    double denominador = std::pow(std::cos(theta), 1.0 / beta);
    double componente1 = numerador / denominador;
    
    // Componente 2: [cos(theta - beta * theta) / W]^((1-beta)/beta)
    double angulo_diferencia = theta - beta * theta;
    double factor_interno = std::cos(angulo_diferencia) / W;
    double componente2 = std::pow(factor_interno, (1.0 - beta) / beta);
    
    // Producto final con el factor de escala
    return escala * componente1 * componente2;
}

} // namespace ctrw