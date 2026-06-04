#ifndef PARAMETERS_HPP
#define PARAMETERS_HPP

#include <string>
#include <random>
#include <stdexcept>

namespace ctrw {

/**
 * @brief Enumeración que define los regímenes de difusión disponibles.
 * 
 * Esta enumeración permite seleccionar explícitamente el tipo de difusión
 * a simular, evitando ambigüedades al deducir el régimen del valor de alpha.
 */
enum class Regimen {
    SUBDIFUSION,   ///< Régimen subdifusivo (0 < alpha < 1). Tiempos de espera Pareto.
    NORMAL,        ///< Régimen de difusión normal (alpha = 1). Tiempos exponenciales.
    SUPERDIFUSION  ///< Régimen superdifusivo (1 < beta < 2). Saltos de Levy.
};

/**
 * @brief Clase que encapsula todos los parámetros de la simulación CTRW.
 * 
 * Esta clase actúa como un contenedor de datos que viaja entre las diferentes
 * clases del proyecto. Almacena los parámetros, los valida y proporciona
 * acceso de solo lectura a través de métodos getter. No contiene lógica de
 * simulación.
 */
class Parameters {
private:
    Regimen regimen_;           ///< Tipo de difusión seleccionado
    double alpha_;              ///< Exponente de subdifusión (0 < alpha < 1)
    double beta_;               ///< Exponente de superdifusión (1 < beta < 2)
    double t_min_;              ///< Tiempo mínimo para distribución Pareto [segundos]
    double sigma_;              ///< Desviación estándar del salto gaussiano [metros]
    double tau_;                ///< Tiempo característico exponencial [segundos]
    int N_trayectorias_;        ///< Número de trayectorias (tamaño ensamble Monte Carlo)
    int N_pasos_;               ///< Número máximo de pasos por trayectoria
    double T_max_;              ///< Tiempo máximo de simulación [segundos]
    unsigned seed_;             ///< Semilla para generador de números aleatorios

public:
    /**
     * @brief Constructor por defecto.
     * 
     * Inicializa los parámetros con valores estándar para subdifusión.
     * Valores predeterminados:
     * - regimen: SUBDIFUSION
     * - alpha: 0.5
     * - beta: 1.5
     * - t_min: 0.01 s
     * - sigma: 1.0 m
     * - tau: 1.0 s
     * - N_trayectorias: 10000
     * - N_pasos: 1000
     * - T_max: 100.0 s
     * - seed: valor aleatorio basado en std::random_device
     */
    Parameters();

    /**
     * @brief Constructor con parámetros explícitos.
     * 
     * @param regimen Tipo de difusión (SUBDIFUSION, NORMAL, SUPERDIFUSION)
     * @param alpha Exponente de subdifusión (solo relevante para SUBDIFUSION)
     * @param beta Exponente de superdifusión (solo relevante para SUPERDIFUSION)
     * @param t_min Tiempo mínimo para distribución Pareto [s]
     * @param sigma Desviación estándar del salto gaussiano [m]
     * @param tau Tiempo característico exponencial [s]
     * @param N_trayectorias Número de trayectorias a simular
     * @param N_pasos Número máximo de pasos por trayectoria
     * @param T_max Tiempo máximo de simulación [s]
     * @param seed Semilla para generador aleatorio
     */
    Parameters(Regimen regimen, double alpha, double beta, double t_min,
               double sigma, double tau, int N_trayectorias, int N_pasos,
               double T_max, unsigned seed);

    /**
     * @brief Valida que todos los parámetros estén en rangos físicamente válidos.
     * 
     * Realiza las siguientes comprobaciones:
     * - Para SUBDIFUSION: 0 < alpha < 1
     * - Para SUPERDIFUSION: 1 < beta < 2
     * - t_min > 0, sigma > 0, tau > 0
     * - N_trayectorias >= 10000 (mínimo para convergencia estadística)
     * - N_pasos > 0, T_max > 0
     * 
     * @throws std::invalid_argument Si algún parámetro está fuera de rango
     */
    void validar() const;

    /**
     * @brief Imprime todos los parámetros por consola.
     * 
     * Utiliza std::cout para mostrar el estado actual de los parámetros
     * en formato legible por el usuario.
     */
    void mostrar() const;

    /**
     * @brief Obtiene el régimen de difusión.
     * @return Regimen actual (SUBDIFUSION, NORMAL o SUPERDIFUSION)
     */
    Regimen get_regimen() const { return regimen_; }

    /**
     * @brief Obtiene el exponente de subdifusión.
     * @return Valor de alpha (0 < alpha < 1 para subdifusión)
     */
    double get_alpha() const { return alpha_; }

    /**
     * @brief Obtiene el exponente de superdifusión.
     * @return Valor de beta (1 < beta < 2 para superdifusión)
     */
    double get_beta() const { return beta_; }

    /**
     * @brief Obtiene el tiempo mínimo para distribución Pareto.
     * @return t_min en segundos
     */
    double get_t_min() const { return t_min_; }

    /**
     * @brief Obtiene la desviación estándar del salto gaussiano.
     * @return sigma en metros
     */
    double get_sigma() const { return sigma_; }

    /**
     * @brief Obtiene el tiempo característico exponencial.
     * @return tau en segundos
     */
    double get_tau() const { return tau_; }

    /**
     * @brief Obtiene el número de trayectorias.
     * @return N_trayectorias (tamaño del ensamble Monte Carlo)
     */
    int get_N_trayectorias() const { return N_trayectorias_; }

    /**
     * @brief Obtiene el número máximo de pasos por trayectoria.
     * @return N_pasos
     */
    int get_N_pasos() const { return N_pasos_; }

    /**
     * @brief Obtiene el tiempo máximo de simulación.
     * @return T_max en segundos
     */
    double get_T_max() const { return T_max_; }

    /**
     * @brief Obtiene la semilla del generador aleatorio.
     * @return Semilla actual
     */
    unsigned get_seed() const { return seed_; }

    /**
     * @brief Establece el régimen de difusión.
     * @param regimen Nuevo régimen (SUBDIFUSION, NORMAL o SUPERDIFUSION)
     */
    void set_regimen(Regimen regimen) { regimen_ = regimen; }

    /**
     * @brief Establece el exponente de subdifusión.
     * @param alpha Nuevo valor de alpha
     */
    void set_alpha(double alpha) { alpha_ = alpha; }

    /**
     * @brief Establece el exponente de superdifusión.
     * @param beta Nuevo valor de beta
     */
    void set_beta(double beta) { beta_ = beta; }

    /**
     * @brief Establece el tiempo mínimo para Pareto.
     * @param t_min Nuevo valor en segundos
     */
    void set_t_min(double t_min) { t_min_ = t_min; }

    /**
     * @brief Establece la desviación del salto gaussiano.
     * @param sigma Nuevo valor en metros
     */
    void set_sigma(double sigma) { sigma_ = sigma; }

    /**
     * @brief Establece el tiempo característico exponencial.
     * @param tau Nuevo valor en segundos
     */
    void set_tau(double tau) { tau_ = tau; }

    /**
     * @brief Establece el número de trayectorias.
     * @param N Nuevo número de trayectorias
     */
    void set_N_trayectorias(int N) { N_trayectorias_ = N; }

    /**
     * @brief Establece el número máximo de pasos.
     * @param N Nuevo número de pasos
     */
    void set_N_pasos(int N) { N_pasos_ = N; }

    /**
     * @brief Establece el tiempo máximo de simulación.
     * @param T_max Nuevo valor en segundos
     */
    void set_T_max(double T_max) { T_max_ = T_max; }

    /**
     * @brief Establece la semilla del generador.
     * @param seed Nueva semilla
     */
    void set_seed(unsigned seed) { seed_ = seed; }
};

} // namespace ctrw

#endif // PARAMETERS_HPP