#!/usr/bin/env python3
"""
Gráfica del Desplazamiento Cuadrático Medio (MSD) en escala log-log.
"""

import numpy as np
import matplotlib.pyplot as plt
import os

plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

def cargar_msd_desde_archivo(archivo):
    """
    Carga los datos de MSD desde un archivo generado por la simulación.
    El MSD está al final del archivo después de la marca '# DESPLAZAMIENTO CUADRATICO MEDIO'
    """
    try:
        with open(archivo, 'r') as f:
            contenido = f.read()
        
        # Buscar la sección de MSD
        if '# DESPLAZAMIENTO CUADRATICO MEDIO (MSD)' in contenido:
            partes = contenido.split('# DESPLAZAMIENTO CUADRATICO MEDIO (MSD)')
            if len(partes) > 1:
                lineas_msd = partes[1].strip().split('\n')
                datos_msd = []
                for linea in lineas_msd:
                    if linea.startswith('#') or linea.startswith('tiempo'):
                        continue
                    if linea.strip():
                        try:
                            vals = linea.strip().split(',')
                            if len(vals) >= 2:
                                t = float(vals[0])
                                msd = float(vals[1])
                                err = float(vals[2]) if len(vals) >= 3 else 0
                                datos_msd.append([t, msd, err])
                        except:
                            continue
                
                if datos_msd:
                    datos_msd = np.array(datos_msd)
                    return datos_msd[:, 0], datos_msd[:, 1], datos_msd[:, 2]
    except Exception as e:
        print(f"  Error: {e}")
    
    return None, None, None

def main():
    os.makedirs('results/graficos', exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 7))
    
    configs = [
        ('results/datos/subdifusion_alpha_0.500000.txt', 'Subdifusión (α=0.5)', 'blue', 'o', 0.5),
        ('results/datos/difusion_normal.txt', 'Difusión Normal (α=1.0)', 'green', 's', 1.0),
        ('results/datos/superdifusion_beta_1.500000.txt', 'Superdifusión (β=1.5)', 'red', '^', 2/1.5)
    ]
    
    print("\n" + "="*50)
    print("Generando gráfica MSD log-log...")
    print("="*50)
    
    for archivo, label, color, marker, alpha_teo in configs:
        print(f"  Procesando: {os.path.basename(archivo)}")
        
        if not os.path.exists(archivo):
            print(f"    ⚠️ Archivo no encontrado")
            continue
        
        t, msd, err = cargar_msd_desde_archivo(archivo)
        
        if t is None or len(t) == 0:
            print(f"    ⚠️ No se encontró MSD en el archivo")
            continue
        
        mask = t > 0
        ax.loglog(t[mask], msd[mask], marker, color=color, markersize=3,
                  label=label, linewidth=1, alpha=0.7)
        
        if err is not None and len(err) == len(t):
            ax.fill_between(t[mask], msd[mask] - err[mask], msd[mask] + err[mask],
                            alpha=0.2, color=color)
        
        # Línea de referencia
        t_ref = np.array([1, 500])
        idx_100 = np.argmin(np.abs(t - 100))
        msd_ref = msd[idx_100] * (t_ref / 100) ** alpha_teo
        ax.loglog(t_ref, msd_ref, '--', color=color, alpha=0.5, linewidth=1.5)
        
        print(f"    ✅ Datos cargados: {len(t)} puntos")
    
    ax.set_xlabel('Tiempo t [s]')
    ax.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax.set_title('Desplazamiento Cuadrático Medio - Escala Log-Log')
    ax.legend()
    ax.grid(True, alpha=0.3, which='both')
    plt.tight_layout()
    plt.savefig('results/graficos/msd_loglog.png', dpi=150)
    plt.close()
    
    print("\n✅ Gráfica guardada: results/graficos/msd_loglog.png")

if __name__ == "__main__":
    main()