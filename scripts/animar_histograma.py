#!/usr/bin/env python3
"""
Animación de la evolución del histograma de posiciones.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import os

# Usar estilo disponible (o comentar esta línea si no funciona)
try:
    plt.style.use('seaborn-darkgrid')
except:
    try:
        plt.style.use('ggplot')
    except:
        pass  # Usar estilo por defecto

plt.rcParams['font.size'] = 12

def crear_animacion_histograma(archivo, titulo, nombre_salida, n_frames=50, x_lim=(-30, 30)):
    """Crea una animación del histograma evolucionando en el tiempo."""
    
    # Cargar datos
    datos_por_trayectoria = {}
    with open(archivo, 'r') as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith('#') or linea.startswith('trayectoria_id'):
                continue
            try:
                partes = linea.split(',')
                if len(partes) >= 3:
                    id_tray = int(float(partes[0]))
                    t = float(partes[1])
                    x = float(partes[2])
                    if id_tray not in datos_por_trayectoria:
                        datos_por_trayectoria[id_tray] = []
                    datos_por_trayectoria[id_tray].append((t, x))
            except:
                continue
    
    if len(datos_por_trayectoria) == 0:
        print(f"    ⚠️ No se encontraron datos en {archivo}")
        return
    
    # Encontrar rango de tiempos
    todos_tiempos = []
    for datos in datos_por_trayectoria.values():
        for t, x in datos:
            if t > 0:
                todos_tiempos.append(t)
    
    if len(todos_tiempos) == 0:
        print(f"    ⚠️ No hay tiempos positivos en {archivo}")
        return
        
    t_min = min(todos_tiempos)
    t_max = max(todos_tiempos)
    
    tiempos_frame = np.linspace(t_min, t_max, n_frames)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    def update(frame):
        ax.clear()
        t_target = tiempos_frame[frame]
        
        # Recolectar posiciones en este tiempo
        posiciones = []
        for datos in datos_por_trayectoria.values():
            for i in range(len(datos)-1):
                t1, x1 = datos[i]
                t2, x2 = datos[i+1]
                if t1 <= t_target <= t2:
                    frac = (t_target - t1) / (t2 - t1) if t2 > t1 else 0
                    x = x1 + frac * (x2 - x1)
                    posiciones.append(x)
                    break
                elif abs(t1 - t_target) < 0.01:
                    posiciones.append(x1)
                    break
        
        if len(posiciones) > 0:
            ax.hist(posiciones, bins=50, density=True, alpha=0.7, 
                   color='blue', edgecolor='black', linewidth=0.5)
            ax.set_xlim(x_lim)
            ax.axvline(x=0, color='red', linestyle='--', alpha=0.5)
            
            # Estadísticas
            media = np.mean(posiciones)
            std_dev = np.std(posiciones)
            ax.text(0.95, 0.95, f't = {t_target:.1f} s\nN = {len(posiciones)}\nμ = {media:.2f}\nσ = {std_dev:.2f}',
                   transform=ax.transAxes, verticalalignment='top',
                   horizontalalignment='right', fontsize=10,
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        else:
            ax.text(0.5, 0.5, f't = {t_target:.1f} s\nSin datos', 
                   transform=ax.transAxes, ha='center', va='center')
        
        ax.set_xlabel('Posición x [m]')
        ax.set_ylabel('Densidad de probabilidad')
        ax.set_title(f'{titulo} - Evolución de la distribución P(x,t)')
        ax.grid(True, alpha=0.3)
    
    ani = FuncAnimation(fig, update, frames=n_frames, repeat=True, interval=100)
    
    # Asegurar que la carpeta existe
    os.makedirs('results/animaciones', exist_ok=True)
    ani.save(f'results/animaciones/{nombre_salida}', writer='pillow', fps=10)
    plt.close()
    print(f"  ✅ {nombre_salida}")

def main():
    os.makedirs('results/animaciones', exist_ok=True)
    
    configs = [
        ('results/datos/subdifusion_alpha_0.500000.txt', 
         'Subdifusión (α=0.5)', 
         'evolucion_histograma_subdifusion.gif',
         (-15, 15)),
        ('results/datos/difusion_normal.txt', 
         'Difusión Normal (α=1.0)', 
         'evolucion_histograma_normal.gif',
         (-30, 30)),
        ('results/datos/superdifusion_beta_1.500000.txt', 
         'Superdifusión (β=1.5)', 
         'evolucion_histograma_superdifusion.gif',
         (-50, 50))
    ]
    
    print("\n" + "="*50)
    print("Generando animaciones de histogramas...")
    print("="*50)
    
    for archivo, titulo, nombre, x_lim in configs:
        print(f"  Procesando: {nombre}")
        if os.path.exists(archivo):
            crear_animacion_histograma(archivo, titulo, nombre, n_frames=50, x_lim=x_lim)
        else:
            print(f"    ⚠️ Archivo no encontrado: {archivo}")
    
    print("\n✅ Animaciones completadas!")

if __name__ == "__main__":
    main()