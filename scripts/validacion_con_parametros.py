#!/usr/bin/env python3
"""
VALIDACIÓN DE RESULTADOS CTRW CON PARÁMETROS DE PRUEBA EXPLÍCITOS

Este script compara los resultados de la simulación con los valores
teóricos esperados para cada régimen de difusión.

Parámetros de prueba fijos:
- Subdifusión: α=0.5, t_min=0.01, sigma=1.0, τ=1.0
- Difusión Normal: τ=1.0, sigma=1.0
- Superdifusión: β=1.5, τ=1.0, sigma=1.0

Ejecutar después de correr las simulaciones con estos parámetros.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import stats, special
import os

# Configuración
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

# ============================================================================
# VALORES TEÓRICOS (calculados con los parámetros de prueba)
# ============================================================================

def msd_subdifusion_teorico(t, alpha=0.5, sigma=1.0, tau=1.0):
    """
    MSD teórico para subdifusión.
    
    Fórmula: MSD(t) = (2 * K_alpha / Gamma(1+alpha)) * t^alpha
    donde: K_alpha = sigma^2 / tau^alpha
    
    Con sigma=1.0, tau=1.0, alpha=0.5:
    K_alpha = 1.0
    Gamma(1.5) = sqrt(pi)/2 ≈ 0.8862269255
    MSD(t) = 2 / 0.8862269255 * t^0.5 ≈ 2.25676 * t^0.5
    """
    K_alpha = (sigma ** 2) / (tau ** alpha)
    gamma = special.gamma(1.0 + alpha)
    return (2.0 * K_alpha / gamma) * (t ** alpha)

def msd_normal_teorico(t, sigma=1.0, tau=1.0):
    """
    MSD teórico para difusión normal.
    
    Fórmula: MSD(t) = 2 * K_1 * t
    donde: K_1 = sigma^2 / (2 * tau)
    
    Con sigma=1.0, tau=1.0:
    K_1 = 1.0 / 2.0 = 0.5
    MSD(t) = 2 * 0.5 * t = t
    """
    K_1 = (sigma ** 2) / (2.0 * tau)
    return 2.0 * K_1 * t

def msd_superdifusion_teorico(t, beta=1.5, sigma=1.0, tau=1.0):
    """
    MSD teórico para superdifusión (pseudo-MSD).
    
    Fórmula: MSD(t) = escala * t^(2/beta)
    donde: escala ≈ (sigma^2 / tau^2) * (2/beta)
    
    Con sigma=1.0, tau=1.0, beta=1.5:
    2/beta = 1.333...
    escala ≈ (1.0 / 1.0) * (2/1.5) = 1.333...
    """
    alpha = 2.0 / beta
    escala = (sigma ** 2) / (tau ** 2) * alpha
    return escala * (t ** alpha)

# ============================================================================
# FUNCIONES PARA CARGAR DATOS DE SIMULACIÓN
# ============================================================================

def cargar_msd_desde_archivo(ruta_archivo):
    """
    Carga los datos de MSD desde un archivo generado por la simulación.
    
    El archivo tiene formato:
    # comentarios...
    tiempo,msd,error_estandar
    1.0,123.456,7.89
    ...
    """
    try:
        with open(ruta_archivo, 'r') as f:
            lineas = f.readlines()
        
        tiempos = []
        msds = []
        errores = []
        
        for linea in lineas:
            linea = linea.strip()
            if not linea or linea.startswith('#'):
                continue
            if linea.startswith('tiempo'):
                continue
            
            partes = linea.split(',')
            if len(partes) >= 2:
                try:
                    t = float(partes[0])
                    msd = float(partes[1])
                    tiempos.append(t)
                    msds.append(msd)
                    if len(partes) >= 3:
                        errores.append(float(partes[2]))
                except:
                    continue
        
        if len(tiempos) == 0:
            print(f"  ⚠️ No se encontraron datos en {ruta_archivo}")
            return None, None, None
        
        return np.array(tiempos), np.array(msds), np.array(errores) if errores else None
    
    except Exception as e:
        print(f"  ❌ Error leyendo {ruta_archivo}: {e}")
        return None, None, None

def extraer_alpha(t, msd, t_min=10):
    """Extrae α mediante regresión lineal en log-log (t >= t_min)."""
    mask = t >= t_min
    t_filt = t[mask]
    msd_filt = msd[mask]
    
    if len(t_filt) < 5:
        return None, None, None
    
    log_t = np.log(t_filt)
    log_msd = np.log(msd_filt)
    
    slope, intercept, r_value, p_value, std_err = stats.linregress(log_t, log_msd)
    
    return slope, r_value**2, std_err

# ============================================================================
# VALIDACIÓN DE SUBDIFUSIÓN
# ============================================================================

def validar_subdifusion():
    print("\n" + "="*70)
    print("1. SUBDIFUSIÓN (α=0.5)")
    print("   Parámetros: t_min=0.01, sigma=1.0, tau=1.0, N_tray=20000, T_max=500")
    print("-"*70)
    
    # Buscar archivo de simulación
    archivo_posibles = [
        "results/datos/subdifusion_alpha_0.500000.txt",
        "results/datos/subdifusion_alpha_0.5.txt",
        "results/datos/subdifusion.txt"
    ]
    
    ruta = None
    for a in archivo_posibles:
        if os.path.exists(a):
            ruta = a
            break
    
    if ruta is None:
        print("   ❌ No se encontró archivo de simulación para subdifusión")
        print("   Ejecute: ./simulador_ctrw (opción 1, alpha=0.5)")
        return False
    
    print(f"   📁 Leyendo: {ruta}")
    t, msd, errores = cargar_msd_desde_archivo(ruta)
    
    if t is None:
        return False
    
    # Calcular valores teóricos
    t_teo = np.linspace(1, 500, 200)
    msd_teo = msd_subdifusion_teorico(t_teo)
    
    # Extraer α de simulación
    alpha_sim, r2, _ = extraer_alpha(t, msd, t_min=10)
    
    if alpha_sim is not None:
        error_pct = abs(alpha_sim - 0.5) / 0.5 * 100
        print(f"\n   📊 α_estimado = {alpha_sim:.4f}")
        print(f"   📊 R² = {r2:.4f}")
        print(f"   📊 Error = {error_pct:.1f}%")
        
        if error_pct < 20:
            print("   ✅ VALIDACIÓN EXITOSA (error < 20%)")
        elif error_pct < 50:
            print("   ⚠️ VALIDACIÓN PARCIAL (error < 50%)")
        else:
            print("   ❌ VALIDACIÓN FALLIDA (error > 50%)")
    
    # Gráfico
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Lineal
    ax1.plot(t, msd, 'bo-', label='Simulación', markersize=4, linewidth=1)
    ax1.plot(t_teo, msd_teo, 'r--', label='Teórica (α=0.5)', linewidth=2)
    ax1.set_xlabel('Tiempo t [s]')
    ax1.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax1.set_title('Subdifusión - MSD lineal')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Log-log
    mask = t > 0
    ax2.loglog(t[mask], msd[mask], 'bo-', label='Simulación', markersize=4)
    ax2.loglog(t_teo, msd_teo, 'r--', label=f'Teórica (α=0.5, pendiente=0.5)', linewidth=2)
    ax2.set_xlabel('Tiempo t [s]')
    ax2.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax2.set_title('Subdifusión - Escala log-log (pendiente = α)')
    ax2.legend()
    ax2.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    os.makedirs('results/graficos', exist_ok=True)
    plt.savefig('results/graficos/validacion_subdifusion.png', dpi=150)
    plt.close()
    print("   ✅ Gráfico guardado: results/graficos/validacion_subdifusion.png")
    
    return True

# ============================================================================
# VALIDACIÓN DE DIFUSIÓN NORMAL
# ============================================================================

def validar_normal():
    print("\n" + "="*70)
    print("2. DIFUSIÓN NORMAL (α=1.0)")
    print("   Parámetros: tau=1.0, sigma=1.0, N_tray=20000, T_max=500")
    print("-"*70)
    
    archivo_posibles = [
        "results/datos/difusion_normal.txt",
        "results/datos/normal.txt",
        "results/datos/difusion_normal_alpha_1.0.txt"
    ]
    
    ruta = None
    for a in archivo_posibles:
        if os.path.exists(a):
            ruta = a
            break
    
    if ruta is None:
        print("   ❌ No se encontró archivo de simulación para difusión normal")
        print("   Ejecute: ./simulador_ctrw (opción 2)")
        return False
    
    print(f"   📁 Leyendo: {ruta}")
    t, msd, errores = cargar_msd_desde_archivo(ruta)
    
    if t is None:
        return False
    
    # Calcular valores teóricos
    t_teo = np.linspace(1, 500, 200)
    msd_teo = msd_normal_teorico(t_teo)
    
    # Extraer α de simulación
    alpha_sim, r2, _ = extraer_alpha(t, msd, t_min=10)
    
    if alpha_sim is not None:
        error_pct = abs(alpha_sim - 1.0) / 1.0 * 100
        print(f"\n   📊 α_estimado = {alpha_sim:.4f}")
        print(f"   📊 R² = {r2:.4f}")
        print(f"   📊 Error = {error_pct:.1f}%")
        
        if error_pct < 20:
            print("   ✅ VALIDACIÓN EXITOSA (error < 20%)")
        elif error_pct < 50:
            print("   ⚠️ VALIDACIÓN PARCIAL (error < 50%)")
        else:
            print("   ❌ VALIDACIÓN FALLIDA (error > 50%)")
    
    # Gráfico
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Lineal
    ax1.plot(t, msd, 'go-', label='Simulación', markersize=4, linewidth=1)
    ax1.plot(t_teo, msd_teo, 'r--', label='Teórica (MSD = t)', linewidth=2)
    ax1.set_xlabel('Tiempo t [s]')
    ax1.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax1.set_title('Difusión Normal - MSD lineal')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Log-log
    mask = t > 0
    ax2.loglog(t[mask], msd[mask], 'go-', label='Simulación', markersize=4)
    ax2.loglog(t_teo, msd_teo, 'r--', label='Teórica (pendiente=1.0)', linewidth=2)
    ax2.set_xlabel('Tiempo t [s]')
    ax2.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax2.set_title('Difusión Normal - Escala log-log (pendiente = α=1.0)')
    ax2.legend()
    ax2.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    plt.savefig('results/graficos/validacion_normal.png', dpi=150)
    plt.close()
    print("   ✅ Gráfico guardado: results/graficos/validacion_normal.png")
    
    return True

# ============================================================================
# VALIDACIÓN DE SUPERDIFUSIÓN
# ============================================================================

def validar_superdifusion():
    print("\n" + "="*70)
    print("3. SUPERDIFUSIÓN (β=1.5 → α=1.333...)")
    print("   Parámetros: beta=1.5, tau=1.0, sigma=1.0, N_tray=50000, T_max=500")
    print("-"*70)
    
    archivo_posibles = [
        "results/datos/superdifusion_beta_1.500000.txt",
        "results/datos/superdifusion_beta_1.5.txt",
        "results/datos/superdifusion.txt"
    ]
    
    ruta = None
    for a in archivo_posibles:
        if os.path.exists(a):
            ruta = a
            break
    
    if ruta is None:
        print("   ❌ No se encontró archivo de simulación para superdifusión")
        print("   Ejecute: ./simulador_ctrw (opción 3, beta=1.5)")
        return False
    
    print(f"   📁 Leyendo: {ruta}")
    t, msd, errores = cargar_msd_desde_archivo(ruta)
    
    if t is None:
        return False
    
    # Calcular valores teóricos
    t_teo = np.linspace(1, 500, 200)
    msd_teo = msd_superdifusion_teorico(t_teo)
    
    # Extraer α de simulación
    alpha_sim, r2, _ = extraer_alpha(t, msd, t_min=10)
    alpha_teo = 2.0 / 1.5
    
    if alpha_sim is not None:
        error_pct = abs(alpha_sim - alpha_teo) / alpha_teo * 100
        print(f"\n   📊 α_estimado = {alpha_sim:.4f}")
        print(f"   📊 R² = {r2:.4f}")
        print(f"   📊 Error = {error_pct:.1f}%")
        print(f"   📊 α_teórico = {alpha_teo:.4f}")
        
        if error_pct < 20:
            print("   ✅ VALIDACIÓN EXITOSA (error < 20%)")
        elif error_pct < 50:
            print("   ⚠️ VALIDACIÓN PARCIAL (error < 50%)")
        else:
            print("   ❌ VALIDACIÓN FALLIDA (error > 50%)")
    
    # Gráfico
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Lineal
    ax1.plot(t, msd, 'mo-', label='Simulación', markersize=4, linewidth=1)
    ax1.plot(t_teo, msd_teo, 'r--', label=f'Teórica (α={alpha_teo:.3f})', linewidth=2)
    ax1.set_xlabel('Tiempo t [s]')
    ax1.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax1.set_title('Superdifusión - MSD lineal')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Log-log
    mask = t > 0
    ax2.loglog(t[mask], msd[mask], 'mo-', label='Simulación', markersize=4)
    ax2.loglog(t_teo, msd_teo, 'r--', label=f'Teórica (pendiente={alpha_teo:.3f})', linewidth=2)
    ax2.set_xlabel('Tiempo t [s]')
    ax2.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax2.set_title('Superdifusión - Escala log-log (pendiente = α)')
    ax2.legend()
    ax2.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    plt.savefig('results/graficos/validacion_superdifusion.png', dpi=150)
    plt.close()
    print("   ✅ Gráfico guardado: results/graficos/validacion_superdifusion.png")
    
    return True

# ============================================================================
# RESUMEN COMPARATIVO
# ============================================================================

def graficar_comparacion_general():
    """Genera un gráfico comparativo de los tres regímenes."""
    print("\n" + "="*70)
    print("4. Generando gráfico comparativo general...")
    print("-"*70)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Colores y etiquetas
    configs = [
        ('subdifusion', 'Subdifusión (α=0.5)', 'blue'),
        ('normal', 'Difusión Normal (α=1.0)', 'green'),
        ('superdifusion', 'Superdifusión (α=1.333)', 'red')
    ]
    
    # Tiempos teóricos
    t_teo = np.linspace(1, 500, 200)
    
    # Gráfico lineal
    for nombre, label, color in configs:
        # Valores teóricos
        if nombre == 'subdifusion':
            msd_teo = msd_subdifusion_teorico(t_teo)
        elif nombre == 'normal':
            msd_teo = msd_normal_teorico(t_teo)
        else:
            msd_teo = msd_superdifusion_teorico(t_teo)
        
        ax1.plot(t_teo, msd_teo, '--', color=color, alpha=0.5, linewidth=1.5)
        ax1.text(t_teo[-1], msd_teo[-1], f'  {label}', color=color, fontsize=10)
    
    ax1.set_xlabel('Tiempo t [s]')
    ax1.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax1.set_title('Comparación teórica de MSD (escala lineal)')
    ax1.grid(True, alpha=0.3)
    
    # Gráfico log-log
    for nombre, label, color in configs:
        if nombre == 'subdifusion':
            msd_teo = msd_subdifusion_teorico(t_teo)
            pendiente = 0.5
        elif nombre == 'normal':
            msd_teo = msd_normal_teorico(t_teo)
            pendiente = 1.0
        else:
            msd_teo = msd_superdifusion_teorico(t_teo)
            pendiente = 2.0/1.5
        
        ax2.loglog(t_teo, msd_teo, '-', color=color, linewidth=2, label=f'{label} (α={pendiente:.3f})')
    
    ax2.set_xlabel('Tiempo t [s]')
    ax2.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
    ax2.set_title('Comparación teórica (escala log-log)')
    ax2.legend()
    ax2.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    plt.savefig('results/graficos/validacion_comparacion_teorica.png', dpi=150)
    plt.close()
    print("   ✅ Gráfico guardado: results/graficos/validacion_comparacion_teorica.png")

# ============================================================================
# EJECUCIÓN PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("VALIDACIÓN CTRW CON PARÁMETROS DE PRUEBA")
    print("="*70)
    print("""
    Para que la validación sea correcta, ejecute las simulaciones con:
    
    1. Subdifusión:   ./simulador_ctrw (opción 1, alpha=0.5)
    2. Difusión Normal: ./simulador_ctrw (opción 2)
    3. Superdifusión:  ./simulador_ctrw (opción 3, beta=1.5)
    
    Use N_trayectorias=20000, T_max=500, semilla=12345 (fija)
    """)
    
    # Crear carpetas necesarias
    os.makedirs('results/graficos', exist_ok=True)
    
    # Ejecutar validaciones
    sub_ok = validar_subdifusion()
    normal_ok = validar_normal()
    super_ok = validar_superdifusion()
    
    # Gráfico comparativo teórico
    graficar_comparacion_general()
    
    # Resumen final
    print("\n" + "="*70)
    print("RESUMEN FINAL")
    print("="*70)
    
    if sub_ok:
        print("✅ Subdifusión: Validación completada")
    else:
        print("❌ Subdifusión: No se pudo validar (falta archivo)")
    
    if normal_ok:
        print("✅ Difusión Normal: Validación completada")
    else:
        print("❌ Difusión Normal: No se pudo validar (falta archivo)")
    
    if super_ok:
        print("✅ Superdifusión: Validación completada")
    else:
        print("❌ Superdifusión: No se pudo validar (falta archivo)")
    
    print("\n" + "="*70)
    print("Archivos generados en results/graficos/:")
    print("  - validacion_subdifusion.png")
    print("  - validacion_normal.png")
    print("  - validacion_superdifusion.png")
    print("  - validacion_comparacion_teorica.png")
    print("="*70)