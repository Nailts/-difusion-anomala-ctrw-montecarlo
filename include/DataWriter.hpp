#ifndef DATAWRITER_HPP
#define DATAWRITER_HPP

#include <string>
#include <vector>
#include <fstream>
#include "Parameters.hpp"

namespace ctrw {

/**
 * @brief Clase para la escritura de resultados de simulación en archivos.
 * 
 * Esta clase encapsula toda la lógica de persistencia de datos,
 * separando la escritura de archivos de la lógica de simulación.
 * Los datos se escriben en formato CSV con separador configurable
 * (por defecto ','), incluyendo cabeceras con metadatos.
 * 
 * Responsabilidades:
 * - Abrir y cerrar archivos de manera segura
 * - Escribir trayectorias completas o puntos individuales
 * - Escribir el MSD calculado con sus errores
 * - Guardar parámetros de simulación en formato legible
 * - Formatear números con precisión controlada
 */
class DataWriter {
private:
    std::ofstream archivo_;     ///< Flujo de salida hacia el archivo
    std::string ruta_;          ///< Ruta completa del archivo
    char separador_;            ///< Separador CSV (por defecto: ',')
    bool abierto_;              ///< Indica si el archivo está abierto
    int precision_;             ///< Número de decimales para números (por defecto: 6)

    /**
     * @brief Formatea un número con la precisión configurada.
     * 
     * Utiliza std::fixed y std::setprecision para evitar
     * notación científica y mantener un formato consistente.
     * 
     * @param valor Número a formatear
     * @return std::string Número formateado como string
     */
    std::string formatear_numero(double valor) const;

public:
    /**
     * @brief Constructor con ruta y separador opcional.
     * 
     * Inicializa el escritor con la ruta del archivo y el separador.
     * NO abre el archivo automáticamente (se debe llamar a abrir()).
     * 
     * @param ruta Ruta completa donde se guardará el archivo
     * @param separador Carácter separador para CSV (por defecto: ',')
     */
    explicit DataWriter(const std::string& ruta, char separador = ',');

    /**
     * @brief Destructor.
     * 
     * Asegura que el archivo se cierre correctamente si estaba abierto.
     */
    ~DataWriter();

    /**
     * @brief Abre el archivo para escritura.
     * 
     * Intenta abrir el archivo en la ruta especificada.
     * Si el archivo ya existe, lo sobrescribe.
     * 
     * @return true si el archivo se abrió correctamente, false en caso contrario
     */
    bool abrir();

    /**
     * @brief Cierra el archivo si está abierto.
     */
    void cerrar();

    /**
     * @brief Verifica si el archivo está abierto.
     * @return true si el archivo está abierto, false en caso contrario
     */
    bool esta_abierto() const;

    /**
     * @brief Escribe la cabecera con metadatos de la simulación.
     * 
     * Escribe líneas comentadas (iniciadas con '#') que contienen
     * información sobre los parámetros de la simulación.
     * También escribe la línea de encabezado de columnas.
     * 
     * @param params Parámetros de la simulación
     */
    void escribir_cabecera(const Parameters& params);

    /**
     * @brief Escribe un punto de una trayectoria.
     * 
     * Formato: "trayectoria_id,tiempo,posicion"
     * 
     * @param trayectoria_id Identificador de la trayectoria
     * @param tiempo Tiempo del evento [segundos]
     * @param posicion Posición de la partícula [metros]
     */
    void escribir_punto(int trayectoria_id, double tiempo, double posicion);

    /**
     * @brief Escribe una trayectoria completa.
     * 
     * Itera sobre todos los eventos de la trayectoria y los escribe
     * uno por uno utilizando escribir_punto().
     * 
     * @param trayectoria_id Identificador de la trayectoria
     * @param eventos Vector de pares (tiempo, posicion)
     */
    void escribir_trayectoria(int trayectoria_id,
                              const std::vector<std::pair<double, double>>& eventos);

    /**
     * @brief Escribe los resultados del MSD (Desplazamiento Cuadrático Medio).
     * 
     * Escribe tres columnas: tiempo, MSD, error estándar.
     * Incluye una cabecera específica para identificar el contenido.
     * 
     * @param tiempos Vector de tiempos de muestreo [segundos]
     * @param msd Vector de valores MSD [metros^2]
     * @param errores Vector de errores estándar [metros^2]
     */
    void escribir_msd(const std::vector<double>& tiempos,
                      const std::vector<double>& msd,
                      const std::vector<double>& errores);

    /**
     * @brief Guarda los parámetros en un archivo separado (método estático).
     * 
     * Este método es estático porque no requiere una instancia de DataWriter.
     * Se utiliza para guardar un resumen legible de los parámetros usados.
     * 
     * @param params Parámetros de la simulación
     * @param ruta Ruta del archivo donde guardar
     */
    static void guardar_parametros(const Parameters& params, const std::string& ruta);

    /**
     * @brief Configura la precisión decimal para los números escritos.
     * 
     * @param precision Número de decimales (por defecto: 6)
     */
    void set_precision(int precision) { precision_ = precision; }
};

} // namespace ctrw

#endif // DATAWRITER_HPP