#!/usr/bin/env python3
"""
Histogramas SIMPLES de posiciones para diferentes tiempos.
"""

import numpy as np
import matplotlib.pyplot as plt
import os

plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

def graficar_histogramas_simple(archivo, titulo, nombre_salida):
    """Genera histogramas simples de todas las posiciones."""
    
    print(f"  Cargando {os.path.basename(archivo)}...")
    
    # Cargar todas las posiciones (sin filtrar por tiempo)
    posiciones = []
    tiempos = []
    
    with open(archivo, 'r') as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith('#') or linea.startswith('trayectoria_id'):
                continue
            try:
                partes = linea.split(',')
                if len(partes) >= 3:
                    t = float(partes[1])
                    x = float(partes[2])
                    if t > 0:  # Ignorar t=0
                        posiciones.append(x)
                        tiempos.append(t)
            except:
                continue
    
    if len(posiciones) == 0:
        print(f"    ❌ No se encontraron datos")
        return None
    
    print(f"    ✅ {len(posiciones)} puntos cargados")
    print(f"    📊 Rango de posiciones: [{min(posiciones):.2f}, {max(posiciones):.2f}]")
    
    # Crear figura con 1 histograma
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.hist(posiciones, bins=50, density=True, alpha=0.7, 
           color='blue', edgecolor='black', linewidth=0.5)
    ax.axvline(x=0, color='red', linestyle='--', alpha=0.7, linewidth=2)
    
    # Estadísticas
    media = np.mean(posiciones)
    std_dev = np.std(posiciones)
    percentiles = np.percentile(posiciones, [25, 50, 75])
    
    stats_text = f'N = {len(posiciones)}\n'
    stats_text += f'μ = {media:.4f}\n'
    stats_text += f'σ = {std_dev:.4f}\n'
    stats_text += f'Q1 = {percentiles[0]:.4f}\n'
    stats_text += f'Mediana = {percentiles[1]:.4f}\n'
    stats_text += f'Q3 = {percentiles[2]:.4f}'
    
    ax.text(0.95, 0.95, stats_text, transform=ax.transAxes,
           verticalalignment='top', horizontalalignment='right',
           fontsize=9, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    ax.set_xlabel('Posición x [m]')
    ax.set_ylabel('Densidad de probabilidad')
    ax.set_title(f'{titulo} - Distribución completa de posiciones')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig

def main():
    os.makedirs('results/graficos', exist_ok=True)
    
    configs = [
        ('results/datos/subdifusion_alpha_0.500000.txt', 
         'Subdifusión (α=0.5)'),
        ('results/datos/difusion_normal.txt', 
         'Difusión Normal (α=1.0)'),
        ('results/datos/superdifusion_beta_1.500000.txt', 
         'Superdifusión (β=1.5)')
    ]
    
    print("\n" + "="*60)
    print("Generando histogramas (distribución completa)")
    print("="*60)
    
    for archivo, titulo in configs:
        nombre = os.path.basename(archivo).replace('.txt', '')
        print(f"\n  Procesando: {nombre}")
        
        if not os.path.exists(archivo):
            print(f"    ⚠️ Archivo no encontrado: {archivo}")
            continue
        
        fig = graficar_histogramas_simple(archivo, titulo, nombre)
        if fig:
            fig.savefig(f'results/graficos/histogramas_{nombre}_completo.png', dpi=150)
            plt.close(fig)
            print(f"    ✅ Guardado: results/graficos/histogramas_{nombre}_completo.png")
        else:
            print(f"    ❌ Error generando gráfica")
    
    print("\n" + "="*60)
    print("¡Histogramas completados!")
    print("="*60)

if __name__ == "__main__":
    main()