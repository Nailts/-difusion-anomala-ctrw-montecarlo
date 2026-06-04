/**
 * @file main.cpp
 * @brief Punto de entrada principal del simulador CTRW.
 * 
 * Este archivo contiene la función principal que coordina toda la simulación.
 * Sus responsabilidades son:
 * 
 * 1. Recibir parámetros del usuario por consola (entrada interactiva)
 * 2. Validar que los parámetros estén en rangos físicamente válidos
 * 3. Crear las instancias de todas las clases necesarias
 * 4. Ejecutar la simulación (método Monte Carlo)
 * 5. Manejar errores y mostrar mensajes informativos
 * 
 * NO contiene lógica de simulación, generación de números aleatorios,
 * escritura de archivos ni almacenamiento de parámetros. Solo ORQUESTA.
 */

#include <iostream>
#include <string>
#include <limits>
#include <random>
#include <cmath>
#include "Parameters.hpp"
#include "RandomGenerator.hpp"
#include "CTRWSimulator.hpp"
#include "DataWriter.hpp"

using namespace ctrw;

// ============================================================================
// FUNCIONES AUXILIARES PARA ENTRADA DE USUARIO
// ============================================================================

/**
 * @brief Limpia el buffer de entrada estándar.
 * 
 * Esta función se utiliza después de operaciones de lectura que pueden
 * dejar caracteres residuales (como saltos de línea) en el buffer.
 * Previene comportamientos erráticos en lecturas posteriores.
 */
void limpiar_buffer() {
    std::cin.clear();
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
}

/**
 * @brief Lee un valor double del usuario con validación de rango.
 * 
 * Solicita al usuario que ingrese un número y continúa pidiéndolo
 * hasta que se ingrese un valor dentro del rango [min, max].
 * 
 * @param mensaje Texto a mostrar al usuario
 * @param min Valor mínimo aceptable (inclusive)
 * @param max Valor máximo aceptable (inclusive)
 * @return double Valor ingresado por el usuario
 */
double leer_double(const std::string& mensaje, double min, double max) {
    double valor;
    while (true) {
        std::cout << mensaje;
        std::cin >> valor;
        
        if (std::cin.fail()) {
            std::cout << "Error: Debe ingresar un numero." << std::endl;
            limpiar_buffer();
        } else if (valor < min || valor > max) {
            std::cout << "Error: El valor debe estar entre " << min << " y " << max << std::endl;
        } else {
            limpiar_buffer();
            return valor;
        }
    }
}

/**
 * @brief Lee un valor entero del usuario con validación de rango.
 * 
 * Solicita al usuario que ingrese un número entero y continúa pidiéndolo
 * hasta que se ingrese un valor dentro del rango [min, max].
 * 
 * @param mensaje Texto a mostrar al usuario
 * @param min Valor mínimo aceptable (inclusive)
 * @param max Valor máximo aceptable (inclusive)
 * @return int Valor ingresado por el usuario
 */
int leer_int(const std::string& mensaje, int min, int max) {
    int valor;
    while (true) {
        std::cout << mensaje;
        std::cin >> valor;
        
        if (std::cin.fail()) {
            std::cout << "Error: Debe ingresar un numero entero." << std::endl;
            limpiar_buffer();
        } else if (valor < min || valor > max) {
            std::cout << "Error: El valor debe estar entre " << min << " y " << max << std::endl;
        } else {
            limpiar_buffer();
            return valor;
        }
    }
}

/**
 * @brief Muestra el menú principal de selección de régimen.
 * 
 * Presenta las opciones disponibles al usuario y retorna la opción elegida.
 * 
 * @return int Opción seleccionada (1 = SUBDIFUSION, 2 = NORMAL, 3 = SUPERDIFUSION)
 */
int menu_principal() {
    std::cout << "\n========================================" << std::endl;
    std::cout << "   SIMULADOR CTRW - DIFUSION ANOMALA    " << std::endl;
    std::cout << "========================================" << std::endl;
    std::cout << "Seleccione el regimen de difusion:" << std::endl;
    std::cout << "  1. Subdifusion (0 < alpha < 1)" << std::endl;
    std::cout << "  2. Difusion normal (alpha = 1)" << std::endl;
    std::cout << "  3. Superdifusion (1 < beta < 2)" << std::endl;
    std::cout << "Ingrese su opcion (1-3): ";
    
    int opcion;
    std::cin >> opcion;
    limpiar_buffer();
    
    return opcion;
}

/**
 * @brief Genera la ruta del archivo de salida según el régimen y parámetros.
 * 
 * Construye un nombre de archivo descriptivo que incluye el régimen y
 * los parámetros relevantes para facilitar la identificación posterior.
 * 
 * @param regimen Régimen de difusión (SUBDIFUSION, NORMAL, SUPERDIFUSION)
 * @param alpha Exponente de subdifusión (para SUBDIFUSION)
 * @param beta Exponente de superdifusión (para SUPERDIFUSION)
 * @return std::string Ruta completa del archivo de salida
 */
std::string generar_ruta_salida(Regimen regimen, double alpha, double beta) {
    std::string base = "results/datos/";
    
    switch (regimen) {
        case Regimen::SUBDIFUSION:
            return base + "subdifusion_alpha_" + std::to_string(alpha) + ".txt";
        case Regimen::NORMAL:
            return base + "difusion_normal.txt";
        case Regimen::SUPERDIFUSION:
            return base + "superdifusion_beta_" + std::to_string(beta) + ".txt";
        default:
            return base + "simulacion.txt";
    }
}

// ============================================================================
// FUNCIÓN PRINCIPAL
// ============================================================================

/**
 * @brief Función principal del programa.
 * 
 * Orquesta toda la simulación:
 * 1. Solicita parámetros al usuario
 * 2. Crea y valida el objeto Parameters
 * 3. Crea las instancias de RandomGenerator, CTRWSimulator y DataWriter
 * 4. Ejecuta la simulación
 * 5. Maneja errores y muestra resultados
 * 
 * @return int Código de retorno (0 = éxito, 1 = error)
 */
int main() {
    // ========================================================================
    // 1. BIENVENIDA Y SELECCIÓN DE RÉGIMEN
    // ========================================================================
    
    int opcion = menu_principal();
    
    Regimen regimen;
    double alpha = 0.5;   // Valor por defecto
    double beta = 1.5;    // Valor por defecto
    
    switch (opcion) {
        case 1:
            regimen = Regimen::SUBDIFUSION;
            alpha = leer_double("Ingrese el exponente alpha (0.01 < alpha < 0.99): ", 0.01, 0.99);
            std::cout << "Régimen seleccionado: SUBDIFUSION (alpha = " << alpha << ")" << std::endl;
            break;
            
        case 2:
            regimen = Regimen::NORMAL;
            alpha = 1.0;  // Fijo para difusión normal
            std::cout << "Régimen seleccionado: DIFUSION NORMAL" << std::endl;
            break;
            
        case 3:
            regimen = Regimen::SUPERDIFUSION;
            beta = leer_double("Ingrese el exponente beta (1.01 < beta < 1.99): ", 1.01, 1.99);
            std::cout << "Régimen seleccionado: SUPERDIFUSION (beta = " << beta << ")" << std::endl;
            break;
            
        default:
            std::cout << "Opcion invalida. Usando valores por defecto (SUBDIFUSION)." << std::endl;
            regimen = Regimen::SUBDIFUSION;
            alpha = 0.5;
            beta = 1.5;
            break;
    }
    
    // ========================================================================
    // 2. PARÁMETROS COMUNES
    // ========================================================================
    
    std::cout << "\n--- PARAMETROS DE LA SIMULACION ---" << std::endl;
    
    double t_min = leer_double("Ingrese t_min (tiempo minimo, >0, ej: 0.01): ", 0.0001, 10.0);
    double sigma = leer_double("Ingrese sigma (desviacion del salto, >0, ej: 1.0): ", 0.01, 10.0);
    double tau = leer_double("Ingrese tau (tiempo caracteristico, >0, ej: 1.0): ", 0.01, 10.0);
    int N_trayectorias = leer_int("Ingrese numero de trayectorias (>= 10000, ej: 10000): ", 1000, 10000000);
    int N_pasos = leer_int("Ingrese pasos por trayectoria (ej: 1000): ", 100, 1000000);
    double T_max = leer_double("Ingrese tiempo maximo de simulacion (ej: 100.0): ", 1.0, 100000.0);
    
    // ========================================================================
    // 3. SEMILLA (opcional)
    // ========================================================================
    
    std::cout << "\n--- SEMILLA ALEATORIA ---" << std::endl;
    std::cout << "Desea ingresar una semilla especifica? (s/n): ";
    char respuesta;
    std::cin >> respuesta;
    limpiar_buffer();
    
    unsigned seed;
    if (respuesta == 's' || respuesta == 'S') {
        seed = static_cast<unsigned>(
            leer_int("Ingrese la semilla (numero entero positivo): ", 1, 1000000000)
        );
    } else {
        // Utilizar std::random_device para obtener una semilla verdaderamente aleatoria
        std::random_device rd;
        seed = rd();
        std::cout << "Usando semilla aleatoria: " << seed << std::endl;
    }
    
    // ========================================================================
    // 4. CREAR Y VALIDAR PARÁMETROS
    // ========================================================================
    
    Parameters params(regimen, alpha, beta, t_min, sigma, tau,
                      N_trayectorias, N_pasos, T_max, seed);
    
    try {
        params.validar();
        params.mostrar();
    } catch (const std::exception& e) {
        std::cerr << "\nError de validacion de parametros:" << std::endl;
        std::cerr << "  " << e.what() << std::endl;
        return 1;
    }

    // Verificar que el régimen se guardó correctamente
    std::cout << "DEBUG: Régimen guardado en Parameters = ";
    switch (params.get_regimen()) {
        case Regimen::SUBDIFUSION: std::cout << "SUBDIFUSION" << std::endl; break;
        case Regimen::NORMAL: std::cout << "NORMAL" << std::endl; break;
        case Regimen::SUPERDIFUSION: std::cout << "SUPERDIFUSION" << std::endl; break;
    }
    
    // ========================================================================
    // 5. CONFIRMACIÓN DEL USUARIO
    // ========================================================================
    
    std::cout << "\nDesea ejecutar la simulacion con estos parametros? (s/n): ";
    std::cin >> respuesta;
    limpiar_buffer();
    
    if (respuesta != 's' && respuesta != 'S') {
        std::cout << "Simulacion cancelada por el usuario." << std::endl;
        return 0;
    }
    
    // ========================================================================
    // 6. CREACIÓN DE OBJETOS Y EJECUCIÓN DE LA SIMULACIÓN
    // ========================================================================
    
    std::cout << "\nIniciando simulacion..." << std::endl;
    std::cout << "========================================" << std::endl;
    
    try {
        // Crear el generador de números aleatorios
        RandomGenerator rng(seed);
        
        // Crear el simulador CTRW (recibe parámetros y generador)
        CTRWSimulator simulador(params, rng);
        
        // Crear el escritor de datos con la ruta apropiada
        std::string ruta_salida = generar_ruta_salida(regimen, alpha, beta);
        DataWriter writer(ruta_salida);
        
        // Abrir el archivo de salida
        if (!writer.abrir()) {
            std::cerr << "Error: No se pudo crear el archivo de salida." << std::endl;
            return 1;
        }
        
        // Escribir la cabecera con los parámetros
        writer.escribir_cabecera(params);
        
        // Ejecutar la simulación (este es el corazón del Monte Carlo)
        simulador.ejecutar(writer);
        
        // Cerrar el archivo de datos
        writer.cerrar();
        
        // Guardar los parámetros en un archivo separado para referencia
        std::string ruta_params = "results/datos/parametros_usados.txt";
        DataWriter::guardar_parametros(params, ruta_params);
        
        // ====================================================================
        // 7. MENSAJE DE ÉXITO
        // ====================================================================
        
        std::cout << "\n========================================" << std::endl;
        std::cout << "     SIMULACION COMPLETADA EXITOSAMENTE" << std::endl;
        std::cout << "========================================" << std::endl;
        std::cout << "\nArchivos generados:" << std::endl;
        std::cout << "  Datos de trayectorias: " << ruta_salida << std::endl;
        std::cout << "  Parametros: " << ruta_params << std::endl;
        std::cout << "\nPara visualizar los resultados, ejecute los scripts de Python:" << std::endl;
        std::cout << "  python3 scripts/graficar_msd.py" << std::endl;
        std::cout << "  python3 scripts/histogramas.py" << std::endl;
        std::cout << "  python3 scripts/trayectorias.py" << std::endl;
        std::cout << "  python3 scripts/convergencia.py" << std::endl;
        
    } catch (const std::exception& e) {
        std::cerr << "\nError durante la simulacion:" << std::endl;
        std::cerr << "  " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}