#!/usr/bin/env python3
"""
Script de validación física de los resultados de simulación CTRW.
Verifica que los datos tengan sentido físico y que los diferentes
regímenes se comporten como se espera.
"""

import numpy as np
import matplotlib.pyplot as plt
import os
from scipy import stats

# Configuración
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

def cargar_trayectorias(archivo, n_trayectorias=5):
    """
    Carga las primeras n_trayectorias de un archivo de trayectorias.
    El archivo tiene formato CSV con cabecera: trayectoria_id,tiempo,posicion
    """
    try:
        # Saltar líneas que empiezan con '#' y la cabecera
        datos = np.loadtxt(archivo, comments='#', delimiter=',', skiprows=1)
    except Exception as e:
        print(f"  Error cargando trayectorias {archivo}: {e}")
        return {}
    
    # Si el archivo está vacío o no tiene datos
    if len(datos.shape) == 1:
        return {}
    
    # Separar por trayectoria
    trayectorias = {}
    for fila in datos:
        if len(fila) >= 3:
            id_tray = int(fila[0])
            t = fila[1]
            x = fila[2]
        else:
            continue
            
        if id_tray not in trayectorias:
            trayectorias[id_tray] = {'t': [], 'x': []}
        trayectorias[id_tray]['t'].append(t)
        trayectorias[id_tray]['x'].append(x)
    
    # Retornar solo las primeras n_trayectorias
    return {k: v for k, v in list(trayectorias.items())[:n_trayectorias]}

def buscar_archivo_msd(archivo_trayectorias):
    """
    Busca el archivo de MSD correspondiente a un archivo de trayectorias.
    Por convención, el MSD está al final del mismo archivo después de una marca.
    """
    try:
        with open(archivo_trayectorias, 'r') as f:
            contenido = f.read()
        
        # Buscar la sección de MSD
        if '# DESPLAZAMIENTO CUADRATICO MEDIO (MSD)' in contenido:
            # Extraer la parte del MSD
            partes = contenido.split('# DESPLAZAMIENTO CUADRATICO MEDIO (MSD)')
            if len(partes) > 1:
                lineas_msd = partes[1].strip().split('\n')
                # Saltar líneas de comentario y cabecera
                datos_msd = []
                for linea in lineas_msd:
                    if linea.startswith('#') or linea.startswith('tiempo'):
                        continue
                    if linea.strip():
                        try:
                            vals = linea.strip().split(',')
                            if len(vals) >= 3:
                                datos_msd.append([float(vals[0]), float(vals[1]), float(vals[2])])
                        except:
                            continue
                
                if datos_msd:
                    datos_msd = np.array(datos_msd)
                    return datos_msd[:, 0], datos_msd[:, 1], datos_msd[:, 2]
    except Exception as e:
        print(f"  Error buscando MSD: {e}")
    
    return None, None, None

def validar_sanidad_trayectorias(archivo):
    """Verifica que el archivo de trayectorias tenga datos válidos."""
    try:
        with open(archivo, 'r') as f:
            lineas = f.readlines()
        
        # Buscar la primera línea de datos (después de la cabecera)
        encontro_datos = False
        for linea in lineas:
            if linea.startswith('trayectoria_id'):
                continue
            if linea.startswith('#'):
                continue
            if linea.strip():
                try:
                    partes = linea.strip().split(',')
                    if len(partes) >= 3:
                        float(partes[1])  # tiempo
                        float(partes[2])  # posición
                        encontro_datos = True
                        break
                except:
                    continue
        
        if encontro_datos:
            print(f"  ✅ Sanidad OK: {os.path.basename(archivo)}")
            return True
        else:
            print(f"  ⚠️ Sin datos válidos: {os.path.basename(archivo)}")
            return False
            
    except Exception as e:
        print(f"  ❌ Error leyendo {archivo}: {e}")
        return False

def graficar_trayectorias(archivo, titulo, color='b'):
    """Grafica las trayectorias de un archivo."""
    trayectorias = cargar_trayectorias(archivo, n_trayectorias=10)
    
    if not trayectorias:
        print(f"  No se pudieron cargar trayectorias de {archivo}")
        return None
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for id_tray, datos in trayectorias.items():
        ax.plot(datos['t'], datos['x'], color=color, alpha=0.5, linewidth=0.8)
    
    ax.set_xlabel('Tiempo t [s]')
    ax.set_ylabel('Posición x(t) [m]')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3)
    
    return fig

def graficar_msd_si_existe(archivo, label, color, marker, ax):
    """Grafica el MSD si existe en el archivo."""
    t, msd, err = buscar_archivo_msd(archivo)
    
    if t is None or len(t) == 0:
        print(f"  ⚠️ No se encontró MSD en {os.path.basename(archivo)}")
        return False
    
    # Filtrar tiempos cero
    mask = t > 0
    t = t[mask]
    msd = msd[mask]
    if len(err) == len(t):
        err = err[mask]
    
    ax.loglog(t, msd, marker, color=color, markersize=4, 
              label=label, linewidth=1.5, alpha=0.8)
    if len(err) == len(t):
        ax.fill_between(t, msd - err, msd + err, alpha=0.2, color=color)
    
    return True

def extraer_alpha_de_archivo(archivo, alpha_teorico):
    """Extrae el exponente α del MSD dentro del archivo."""
    t, msd, err = buscar_archivo_msd(archivo)
    
    if t is None or len(t) < 5:
        return None, None, "No se encontró MSD o datos insuficientes"
    
    # Filtrar tiempos > 1 para evitar transitorios
    mask = t > 1.0
    t_filt = t[mask]
    msd_filt = msd[mask]
    
    if len(t_filt) < 5:
        return None, None, "Pocos puntos para regresión (t<1)"
    
    log_t = np.log(t_filt)
    log_msd = np.log(msd_filt)
    
    slope, intercept, r_value, p_value, std_err = stats.linregress(log_t, log_msd)
    
    alpha_estimado = slope
    error = abs(alpha_estimado - alpha_teorico) / alpha_teorico * 100 if alpha_teorico > 0 else 100
    
    return alpha_estimado, error, r_value**2

# ============================================================================
# EJECUCIÓN PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("VALIDACIÓN FÍSICA DE RESULTADOS CTRW")
    print("="*60)
    
    # Verificar archivos existentes
    datos_dir = "results/datos"
    if not os.path.exists(datos_dir):
        print(f"\n❌ La carpeta {datos_dir} no existe.")
        print("   Debes ejecutar la simulación primero:")
        print("   ./simulador_ctrw")
        exit(1)
    
    archivos = [f for f in os.listdir(datos_dir) if f.endswith('.txt') and f != 'parametros_usados.txt']
    
    print("\n📁 Archivos de datos encontrados:")
    for f in archivos:
        print(f"    - {f}")
    
    if len(archivos) == 0:
        print("\n❌ No hay archivos de datos para validar.")
        print("\nEjecuta las simulaciones:")
        print("  ./simulador_ctrw   # Opción 1: Subdifusión (alpha=0.5)")
        print("  ./simulador_ctrw   # Opción 2: Difusión Normal")
        print("  ./simulador_ctrw   # Opción 3: Superdifusión (beta=1.5)")
        exit(1)
    
    # Validar sanidad de cada archivo
    print("\n1. Validando sanidad de los datos...")
    for archivo in archivos:
        ruta = f"results/datos/{archivo}"
        validar_sanidad_trayectorias(ruta)
    
    # Generar gráficos individuales
    print("\n2. Generando gráficos de trayectorias...")
    os.makedirs('results/graficos', exist_ok=True)
    
    for archivo in archivos:
        ruta = f"results/datos/{archivo}"
        nombre = os.path.splitext(archivo)[0]
        
        if 'subdifusion' in archivo:
            titulo = f'Subdifusión (α=0.5) - {nombre}'
            color = 'blue'
        elif 'normal' in archivo:
            titulo = f'Difusión Normal - {nombre}'
            color = 'green'
        elif 'superdifusion' in archivo:
            titulo = f'Superdifusión - {nombre}'
            color = 'red'
        else:
            titulo = f'Trayectorias - {nombre}'
            color = 'black'
        
        fig = graficar_trayectorias(ruta, titulo, color)
        if fig:
            fig.savefig(f'results/graficos/trayectorias_{nombre}.png', dpi=150)
            plt.close(fig)
            print(f"  ✅ Gráfico guardado: results/graficos/trayectorias_{nombre}.png")
    
    # Gráfico comparativo de MSD
    print("\n3. Generando gráfico comparativo de MSD...")
    fig, ax = plt.subplots(figsize=(10, 7))
    
    tiene_msd = False
    for archivo in archivos:
        ruta = f"results/datos/{archivo}"
        if 'subdifusion' in archivo:
            label = 'Subdifusión (α=0.5)'
            color = 'blue'
            marker = 'o'
        elif 'normal' in archivo:
            label = 'Difusión Normal (α=1.0)'
            color = 'green'
            marker = 's'
        elif 'superdifusion' in archivo:
            label = 'Superdifusión (β=1.5)'
            color = 'red'
            marker = '^'
        else:
            continue
        
        if graficar_msd_si_existe(ruta, label, color, marker, ax):
            tiene_msd = True
    
    if tiene_msd:
        ax.set_xlabel('Tiempo t [s]')
        ax.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
        ax.set_title('Comparación de MSD entre regímenes (escala log-log)')
        ax.legend()
        ax.grid(True, alpha=0.3, which='both')
        plt.tight_layout()
        plt.savefig('results/graficos/validacion_msd_comparativo.png', dpi=150)
        plt.close()
        print("  ✅ Gráfico guardado: results/graficos/validacion_msd_comparativo.png")
    else:
        print("  ⚠️ No se encontraron datos de MSD en los archivos")
    
    # Validación cuantitativa
    print("\n4. Validación cuantitativa (extracción de α)...")
    print("="*50)
    
    for archivo in archivos:
        ruta = f"results/datos/{archivo}"
        
        if 'subdifusion' in archivo:
            alpha_teorico = 0.5
            nombre = "Subdifusión"
        elif 'normal' in archivo:
            alpha_teorico = 1.0
            nombre = "Difusión Normal"
        elif 'superdifusion' in archivo:
            # Para β=1.5, α = 2/β = 1.333...
            alpha_teorico = 2.0 / 1.5
            nombre = "Superdifusión"
        else:
            continue
        
        alpha_est, error, r2 = extraer_alpha_de_archivo(ruta, alpha_teorico)
        
        if alpha_est is None:
            print(f"  ⚠️ {nombre}: {error}")
        else:
            estado = "✅" if error < 15 else "⚠️"
            print(f"  {estado} {nombre}: α_teórico={alpha_teorico:.3f}, "
                  f"α_estimado={alpha_est:.3f}, error={error:.1f}%, R²={r2:.4f}")
    
    print("\n" + "="*60)
    print("RESUMEN")
    print("="*60)
    print("""
    Para completar la validación, ejecuta las simulaciones faltantes:
    
    1. Difusión Normal:
       ./simulador_ctrw  → elegir opción 2
    
    2. Superdifusión:
       ./simulador_ctrw  → elegir opción 3, beta=1.5
    
    Luego vuelve a ejecutar:
       python3 scripts/validar_resultados.py
    """)