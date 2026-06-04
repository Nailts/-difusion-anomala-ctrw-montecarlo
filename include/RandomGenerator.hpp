#ifndef RANDOM_GENERATOR_HPP
#define RANDOM_GENERATOR_HPP

#include <random>
#include <cmath>

namespace ctrw {

/**
 * @brief Clase que encapsula todos los generadores de números aleatorios.
 * 
 * Esta clase centraliza la generación de números pseudoaleatorios con
 * diferentes distribuciones necesarias para la simulación CTRW:
 * - Distribución uniforme (base para transformada inversa)
 * - Distribución de Pareto (tiempos de espera para subdifusión)
 * - Distribución exponencial (tiempos de espera para normal y superdifusión)
 * - Distribución normal (saltos para subdifusión y normal)
 * - Distribución de Levy estable (saltos para superdifusión, algoritmo CMS)
 * 
 * El uso de una clase separada garantiza:
 * - Reproducibilidad: misma semilla produce mismos resultados
 * - Centralización: toda la generación aleatoria en un solo lugar
 * - Encapsulamiento: los detalles de implementación quedan ocultos
 */
class RandomGenerator {
private:
    std::mt19937 gen_;                              ///< Motor Mersenne Twister (periodo 2^19937-1)
    std::uniform_real_distribution<double> dist_uniform_;  ///< Distribucion uniforme en [0,1)
    unsigned seed_;                                 ///< Semilla actual (para reproducibilidad)

public:
    /**
     * @brief Constructor con semilla opcional.
     * 
     * Inicializa el motor Mersenne Twister con la semilla proporcionada.
     * Si no se especifica semilla, se utiliza std::random_device para
     * obtener una semilla verdaderamente aleatoria del sistema.
     * 
     * @param seed Semilla para el generador (por defecto: aleatoria)
     */
    explicit RandomGenerator(unsigned seed = std::random_device{}());

    /**
     * @brief Cambia la semilla del generador.
     * 
     * Permite reinicializar la secuencia de números aleatorios.
     * Util para reproducir ejecuciones anteriores.
     * 
     * @param seed Nueva semilla
     */
    void set_seed(unsigned seed);

    /**
     * @brief Obtiene la semilla actual.
     * @return Semilla almacenada
     */
    unsigned get_seed() const { return seed_; }

    /**
     * @brief Genera un número uniforme en [0,1).
     * 
     * Esta es la distribución base para el método de transformada inversa.
     * Todas las demás distribuciones se generan a partir de esta.
     * 
     * @return double en el intervalo [0,1)
     */
    double uniform();

    /**
     * @brief Genera un tiempo de espera con distribución de Pareto.
     * 
     * La distribución de Pareto se define por su función de supervivencia:
     * P(Δt > t) = (t_min / t)^alpha para t >= t_min
     * 
     * Mediante el método de transformada inversa:
     * Δt = t_min * U^(-1/alpha), donde U ~ Uniform(0,1)
     * 
     * Esta distribución tiene media infinita cuando alpha <= 1,
     * lo que produce el comportamiento subdifusivo.
     * 
     * @param alpha Exponente de Pareto (0 < alpha < 1)
     * @param t_min Tiempo mínimo (escala) [segundos]
     * @return Tiempo de espera generado [segundos]
     */
    double generar_pareto(double alpha, double t_min);

    /**
     * @brief Genera un tiempo de espera con distribución exponencial.
     * 
     * La distribución exponencial tiene función de densidad:
     * w(t) = (1/tau) * exp(-t/tau)
     * 
     * Mediante el método de transformada inversa:
     * Δt = -tau * ln(U), donde U ~ Uniform(0,1)
     * 
     * Esta distribución tiene media finita (tau) y produce difusión normal
     * cuando se combina con saltos Gaussianos.
     * 
     * @param tau Tiempo característico [segundos]
     * @return Tiempo de espera generado [segundos]
     */
    double generar_exponencial(double tau);

    /**
     * @brief Genera un salto con distribución normal (Gaussiana).
     * 
     * Distribución normal con media 0 y desviación estándar sigma.
     * Su función de densidad es:
     * f(x) = (1/sqrt(2πσ^2)) * exp(-x^2/(2σ^2))
     * 
     * Esta distribución tiene varianza finita (sigma^2) y se utiliza
     * en subdifusión y difusión normal.
     * 
     * @param sigma Desviación estándar [metros]
     * @return Salto generado [metros]
     */
    double generar_gaussiana(double sigma);

    /**
     * @brief Genera un salto con distribución de Levy estable simétrica.
     * 
     * Implementa el algoritmo de Chambers-Mallows-Stuck (CMS) para
     * generar variables aleatorias con distribución α-estable simétrica.
     * 
     * La distribución tiene función característica:
     * φ(k) = exp(-|c k|^beta)
     * 
     * Su cola decae como |x|^{-1-beta}, lo que implica varianza infinita
     * para beta < 2, produciendo superdifusión.
     * 
     * El algoritmo CMS (Chambers, Mallows & Stuck, 1976):
     * 1. Generar θ ~ Uniform(-π/2, π/2)
     * 2. Generar W ~ Exponencial(1) (media 1)
     * 3. Calcular X = [sin(beta θ) / (cos θ)^(1/beta)] * [cos(θ - beta θ) / W]^((1-beta)/beta)
     * 
     * @param beta Exponente de Levy (1 < beta < 2)
     * @param escala Factor de escala (coeficiente de difusión generalizado)
     * @return Salto generado [metros]
     */
    double generar_levy(double beta, double escala);
};

} // namespace ctrw

#endif // RANDOM_GENERATOR_HPP