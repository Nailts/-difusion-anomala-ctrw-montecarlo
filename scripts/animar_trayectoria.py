#!/usr/bin/env python3
"""
Animación de una trayectoria individual.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import os

# Usar estilo disponible
try:
    plt.style.use('seaborn-darkgrid')
except:
    try:
        plt.style.use('ggplot')
    except:
        pass

plt.rcParams['font.size'] = 12

def crear_animacion_trayectoria(archivo, titulo, nombre_salida, id_trayectoria=0):
    """Crea una animación de una trayectoria específica."""
    
    # Cargar datos de la trayectoria específica
    tiempos = []
    posiciones = []
    
    with open(archivo, 'r') as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith('#') or linea.startswith('trayectoria_id'):
                continue
            try:
                partes = linea.split(',')
                if len(partes) >= 3:
                    id_tray = int(float(partes[0]))
                    if id_tray == id_trayectoria:
                        t = float(partes[1])
                        x = float(partes[2])
                        if t > 0:
                            tiempos.append(t)
                            posiciones.append(x)
            except:
                continue
    
    if len(tiempos) == 0:
        print(f"    ⚠️ No se encontró trayectoria {id_trayectoria} en {archivo}")
        return
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Línea que se va dibujando
    line, = ax.plot([], [], 'b-', linewidth=1.5, alpha=0.7)
    # Punto actual
    point, = ax.plot([], [], 'ro', markersize=8)
    
    # Calcular límites
    t_max = max(tiempos)
    x_min = min(posiciones)
    x_max = max(posiciones)
    x_range = max(abs(x_min), abs(x_max))
    
    ax.set_xlim(0, t_max)
    ax.set_ylim(x_min - x_range*0.1, x_max + x_range*0.1)
    ax.set_xlabel('Tiempo t [s]')
    ax.set_ylabel('Posición x(t) [m]')
    ax.set_title(f'{titulo} - Trayectoria de una partícula')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    
    def update(frame):
        if frame < len(tiempos):
            line.set_data(tiempos[:frame+1], posiciones[:frame+1])
            point.set_data([tiempos[frame]], [posiciones[frame]])
        return line, point
    
    ani = FuncAnimation(fig, update, frames=len(tiempos), repeat=True, interval=50)
    
    os.makedirs('results/animaciones', exist_ok=True)
    ani.save(f'results/animaciones/{nombre_salida}', writer='pillow', fps=20)
    plt.close()
    print(f"  ✅ {nombre_salida}")

def main():
    os.makedirs('results/animaciones', exist_ok=True)
    
    configs = [
        ('results/datos/subdifusion_alpha_0.500000.txt', 
         'Subdifusión (α=0.5)', 
         'trayectoria_subdifusion.gif'),
        ('results/datos/difusion_normal.txt', 
         'Difusión Normal (α=1.0)', 
         'trayectoria_normal.gif'),
        ('results/datos/superdifusion_beta_1.500000.txt', 
         'Superdifusión (β=1.5)', 
         'trayectoria_superdifusion.gif')
    ]
    
    print("\n" + "="*50)
    print("Generando animaciones de trayectorias...")
    print("="*50)
    
    for archivo, titulo, nombre in configs:
        print(f"  Procesando: {nombre}")
        if os.path.exists(archivo):
            crear_animacion_trayectoria(archivo, titulo, nombre, id_trayectoria=0)
        else:
            print(f"    ⚠️ Archivo no encontrado: {archivo}")
    
    print("\n✅ Animaciones completadas!")

if __name__ == "__main__":
    main()