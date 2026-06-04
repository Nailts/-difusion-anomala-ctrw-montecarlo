#!/usr/bin/env python3
"""
Gráfica de trayectorias individuales para cada régimen de difusión.
"""

import numpy as np
import matplotlib.pyplot as plt
import os

plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

def graficar_trayectorias(archivo, titulo, color, n_trayectorias=15):
    """Grafica las primeras n_trayectorias de un archivo."""
    try:
        # Leer el archivo línea por línea para saltar comentarios
        with open(archivo, 'r') as f:
            lineas = f.readlines()
        
        # Encontrar dónde empiezan los datos (después de la cabecera)
        datos_lineas = []
        for linea in lineas:
            linea = linea.strip()
            if not linea or linea.startswith('#'):
                continue
            if linea.startswith('trayectoria_id'):
                continue
            datos_lineas.append(linea)
        
        # Convertir a array numérico
        datos = []
        for linea in datos_lineas:
            partes = linea.split(',')
            if len(partes) >= 3:
                try:
                    datos.append([float(partes[0]), float(partes[1]), float(partes[2])])
                except:
                    continue
        
        datos = np.array(datos)
        
    except Exception as e:
        print(f"  Error cargando {archivo}: {e}")
        return None
    
    if len(datos) == 0:
        print(f"  No hay datos en {archivo}")
        return None
    
    # Separar por trayectoria
    trayectorias = {}
    for fila in datos:
        id_tray = int(fila[0])
        t = fila[1]
        x = fila[2]
        if id_tray not in trayectorias:
            trayectorias[id_tray] = {'t': [], 'x': []}
        trayectorias[id_tray]['t'].append(t)
        trayectorias[id_tray]['x'].append(x)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    count = 0
    for id_tray, vals in trayectorias.items():
        if count >= n_trayectorias:
            break
        ax.plot(vals['t'], vals['x'], color=color, alpha=0.5, linewidth=0.8)
        count += 1
    
    ax.set_xlabel('Tiempo t [s]')
    ax.set_ylabel('Posición x(t) [m]')
    ax.set_title(titulo)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    return fig

def main():
    os.makedirs('results/graficos', exist_ok=True)
    
    configs = [
        ('results/datos/subdifusion_alpha_0.500000.txt', 
         'Subdifusión (α=0.5) - Trayectorias individuales', 'blue'),
        ('results/datos/difusion_normal.txt', 
         'Difusión Normal (α=1.0) - Trayectorias individuales', 'green'),
        ('results/datos/superdifusion_beta_1.500000.txt', 
         'Superdifusión (β=1.5) - Trayectorias individuales', 'red')
    ]
    
    print("\n" + "="*50)
    print("Generando gráficas de trayectorias...")
    print("="*50)
    
    for archivo, titulo, color in configs:
        nombre = os.path.basename(archivo).replace('.txt', '')
        print(f"  Procesando: {nombre}")
        
        if not os.path.exists(archivo):
            print(f"    ⚠️ Archivo no encontrado: {archivo}")
            continue
        
        fig = graficar_trayectorias(archivo, titulo, color)
        if fig:
            fig.savefig(f'results/graficos/trayectorias_{nombre}.png', dpi=150)
            plt.close(fig)
            print(f"    ✅ Guardado: results/graficos/trayectorias_{nombre}.png")
        else:
            print(f"    ❌ Error generando gráfica")
    
    print("\n✅ Gráficas de trayectorias completadas.")

if __name__ == "__main__":
    main()