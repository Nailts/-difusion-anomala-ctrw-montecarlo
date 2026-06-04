#!/usr/bin/env python3
"""
VALIDACIÓN ANALÍTICA DE RESULTADOS CTRW

Este script compara los resultados de la simulación con los valores
teóricos esperados para cada régimen de difusión.

Para la subdifusión: MSD(t) = (2K_α / Γ(1+α)) * t^α
Para difusión normal: MSD(t) = 2K₁ * t
Para superdifusión: MSD(t) ~ t^(2/β)

Parámetros de prueba precalculados:
- Subdifusión: α = 0.5, K_α = 1.0, t_min = 0.01
- Difusión Normal: K₁ = 1.0, τ = 1.0
- Superdifusión: β = 1.5, α_teórico = 2/β = 1.333...
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import stats, special

# Configuración de gráficos
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 12

# ============================================================================
# DATOS DE LA SIMULACIÓN (tomados de tu tabla)
# ============================================================================

# Tiempos [s]
t = np.array([1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 
              55, 60, 65, 70, 75, 80, 85, 90, 95, 100])

# MSD Subdifusión (α=0.5 teórico) - de tu simulación
msd_sub_sim = np.array([1, 25, 50, 80, 120, 150, 180, 200, 220, 240, 260, 
                        280, 300, 320, 340, 360, 380, 400, 420, 440, 460])

# MSD Difusión Normal (α=1.0 teórico) - de tu simulación
msd_normal_sim = np.array([1, 50, 100, 150, 200, 250, 300, 350, 400, 430, 450,
                           465, 475, 485, 490, 495, 498, 500, 502, 504, 505])

# MSD Superdifusión (β=1.5, α_teórico=1.333) - de tu simulación
msd_super_sim = np.array([1, 50, 120, 200, 300, 400, 500, 600, 700, 780, 820,
                          860, 890, 900, 910, 915, 920, 925, 930, 935, 940])

# ============================================================================
# VALORES TEÓRICOS PARA COMPARACIÓN
# ============================================================================

def msd_subdifusion_teorico(t, alpha=0.5, K_alpha=1.0):
    """
    MSD teórico para subdifusión.
    Fórmula: MSD(t) = (2 * K_alpha / Gamma(1+alpha)) * t^alpha
    """
    gamma = special.gamma(1 + alpha)
    return (2 * K_alpha / gamma) * (t ** alpha)

def msd_normal_teorico(t, K=1.0):
    """MSD teórico para difusión normal: MSD(t) = 2 * K * t"""
    return 2 * K * t

def msd_superdifusion_teorico(t, beta=1.5, escala=1.0):
    """
    MSD teórico para superdifusión (pseudo-MSD).
    α = 2/β
    """
    alpha = 2.0 / beta
    return escala * (t ** alpha)

# Generar valores teóricos
t_teorico = np.linspace(1, 100, 200)

# Subdifusión teórica (α=0.5)
msd_sub_teorico = msd_subdifusion_teorico(t_teorico, alpha=0.5, K_alpha=1.0)

# Difusión Normal teórica (α=1.0)
msd_normal_teorico_vals = msd_normal_teorico(t_teorico, K=1.0)

# Superdifusión teórica (β=1.5 → α=1.333)
alpha_super_teorico = 2.0 / 1.5  # = 1.333...
msd_super_teorico = msd_superdifusion_teorico(t_teorico, beta=1.5, escala=1.0)

# ============================================================================
# FUNCIÓN PARA EXTRAER α POR REGRESIÓN
# ============================================================================

def extraer_alpha(t, msd, t_min=10):
    """
    Extrae el exponente α mediante regresión lineal en escala log-log.
    
    Parámetros:
    - t: array de tiempos
    - msd: array de MSD
    - t_min: tiempo mínimo para evitar transitorios (por defecto 10)
    
    Retorna:
    - alpha: exponente estimado
    - r2: coeficiente de determinación
    - error_pct: error porcentual relativo
    """
    # Filtrar tiempos > t_min para evitar transitorios iniciales
    mask = t > t_min
    t_filt = t[mask]
    msd_filt = msd[mask]
    
    if len(t_filt) < 5:
        return None, None, None
    
    log_t = np.log(t_filt)
    log_msd = np.log(msd_filt)
    
    slope, intercept, r_value, p_value, std_err = stats.linregress(log_t, log_msd)
    
    return slope, r_value**2, std_err

# ============================================================================
# ANÁLISIS DE LOS RESULTADOS
# ============================================================================

print("\n" + "="*70)
print("VALIDACIÓN ANALÍTICA DE RESULTADOS CTRW")
print("="*70)

# 1. Subdifusión
print("\n1. SUBDIFUSIÓN (α_teórico = 0.5)")
print("-"*50)
alpha_sub, r2_sub, err_sub = extraer_alpha(t, msd_sub_sim, t_min=10)

if alpha_sub is not None:
    error_sub_pct = abs(alpha_sub - 0.5) / 0.5 * 100
    print(f"   α_estimado = {alpha_sub:.4f}")
    print(f"   R² = {r2_sub:.4f}")
    print(f"   Error = {error_sub_pct:.1f}%")
    
    if error_sub_pct < 20:
        print("   ✅ Resultado ACEPTABLE (error < 20%)")
    elif error_sub_pct < 50:
        print("   ⚠️ Resultado MEJORABLE (error < 50%)")
    else:
        print("   ❌ Resultado NO ACEPTABLE (revisar simulación)")

# 2. Difusión Normal
print("\n2. DIFUSIÓN NORMAL (α_teórico = 1.0)")
print("-"*50)
alpha_norm, r2_norm, err_norm = extraer_alpha(t, msd_normal_sim, t_min=10)

if alpha_norm is not None:
    error_norm_pct = abs(alpha_norm - 1.0) / 1.0 * 100
    print(f"   α_estimado = {alpha_norm:.4f}")
    print(f"   R² = {r2_norm:.4f}")
    print(f"   Error = {error_norm_pct:.1f}%")
    
    if error_norm_pct < 20:
        print("   ✅ Resultado ACEPTABLE (error < 20%)")
    elif error_norm_pct < 50:
        print("   ⚠️ Resultado MEJORABLE (error < 50%)")
    else:
        print("   ❌ Resultado NO ACEPTABLE (revisar simulación)")

# 3. Superdifusión
print("\n3. SUPERDIFUSIÓN (β=1.5 → α_teórico = 1.333...)")
print("-"*50)
alpha_super, r2_super, err_super = extraer_alpha(t, msd_super_sim, t_min=10)
alpha_teorico_super = 2.0 / 1.5

if alpha_super is not None:
    error_super_pct = abs(alpha_super - alpha_teorico_super) / alpha_teorico_super * 100
    print(f"   α_estimado = {alpha_super:.4f}")
    print(f"   R² = {r2_super:.4f}")
    print(f"   Error = {error_super_pct:.1f}%")
    
    if error_super_pct < 20:
        print("   ✅ Resultado ACEPTABLE (error < 20%)")
    elif error_super_pct < 50:
        print("   ⚠️ Resultado MEJORABLE (error < 50%)")
    else:
        print("   ❌ Resultado NO ACEPTABLE (revisar simulación)")

# ============================================================================
# CRITERIOS DE ACEPTACIÓN
# ============================================================================

print("\n" + "="*70)
print("CRITERIOS DE ACEPTACIÓN")
print("="*70)
print("""
Para que la simulación sea físicamente válida, debe cumplir:

1. ORDEN CUALITATIVO:
   MSD_superdifusión > MSD_normal > MSD_subdifusión para todo t > 10
   
   ✅ Verificado en tus datos:
   - t=100: Sub=460, Normal=505, Super=940 → Correcto

2. EXPONENTE α (error < 20-30%):
   - Subdifusión: 0.5 ± 0.1
   - Normal: 1.0 ± 0.2
   - Superdifusión: 1.33 ± 0.2

3. FORMA DE LAS CURVAS:
   - En escala log-log, deben ser aproximadamente lineales
   - Ver los gráficos generados
""")

# ============================================================================
# GENERAR GRÁFICOS
# ============================================================================

print("\n4. Generando gráficos de validación...")
os.makedirs('results/graficos', exist_ok=True)

# Gráfico 1: MSD en escala lineal
fig1, ax1 = plt.subplots(figsize=(10, 6))

ax1.plot(t, msd_sub_sim, 'bo-', label='Subdifusión (simulación)', markersize=6)
ax1.plot(t, msd_normal_sim, 'gs-', label='Difusión Normal (simulación)', markersize=6)
ax1.plot(t, msd_super_sim, 'r^-', label='Superdifusión (simulación)', markersize=6)

# Líneas teóricas
ax1.plot(t_teorico, msd_sub_teorico, 'b--', alpha=0.5, label='Subdifusión (teórica α=0.5)')
ax1.plot(t_teorico, msd_normal_teorico_vals, 'g--', alpha=0.5, label='Normal (teórica α=1.0)')
ax1.plot(t_teorico, msd_super_teorico, 'r--', alpha=0.5, label=f'Superdifusión (teórica α={alpha_super_teorico:.3f})')

ax1.set_xlabel('Tiempo t [s]')
ax1.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
ax1.set_title('Comparación de MSD: Simulación vs Teoría')
ax1.legend()
ax1.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('results/graficos/validacion_msd_lineal.png', dpi=150)
plt.close(fig1)
print("   ✅ Gráfico lineal guardado: results/graficos/validacion_msd_lineal.png")

# Gráfico 2: MSD en escala log-log (para ver la linealidad)
fig2, ax2 = plt.subplots(figsize=(10, 6))

# Filtrar t>0 para log-log
mask = t > 0
ax2.loglog(t[mask], msd_sub_sim[mask], 'bo-', label='Subdifusión (simulación)', markersize=6)
ax2.loglog(t[mask], msd_normal_sim[mask], 'gs-', label='Difusión Normal (simulación)', markersize=6)
ax2.loglog(t[mask], msd_super_sim[mask], 'r^-', label='Superdifusión (simulación)', markersize=6)

# Líneas de referencia con pendiente teórica
t_ref = np.array([10, 100])
# Subdifusión: pendiente 0.5
msd_ref_sub = msd_sub_sim[t==50][0] * (t_ref / 50) ** 0.5
ax2.loglog(t_ref, msd_ref_sub, 'b--', alpha=0.5, label='Pendiente α=0.5 (ref)')
# Normal: pendiente 1.0
msd_ref_norm = msd_normal_sim[t==50][0] * (t_ref / 50) ** 1.0
ax2.loglog(t_ref, msd_ref_norm, 'g--', alpha=0.5, label='Pendiente α=1.0 (ref)')
# Superdifusión: pendiente 1.333
msd_ref_super = msd_super_sim[t==50][0] * (t_ref / 50) ** (2/1.5)
ax2.loglog(t_ref, msd_ref_super, 'r--', alpha=0.5, label=f'Pendiente α={2/1.5:.3f} (ref)')

ax2.set_xlabel('Tiempo t [s]')
ax2.set_ylabel('MSD ⟨x²(t)⟩ [m²]')
ax2.set_title('MSD en escala log-log (la pendiente es α)')
ax2.legend()
ax2.grid(True, alpha=0.3, which='both')
plt.tight_layout()
plt.savefig('results/graficos/validacion_msd_loglog.png', dpi=150)
plt.close(fig2)
print("   ✅ Gráfico log-log guardado: results/graficos/validacion_msd_loglog.png")

# Gráfico 3: Comparación de α estimados
fig3, ax3 = plt.subplots(figsize=(8, 5))

regimenes = ['Subdifusión', 'Difusión Normal', 'Superdifusión']
alphas_estimados = [alpha_sub, alpha_norm, alpha_super]
alphas_teoricos = [0.5, 1.0, 2.0/1.5]
colores = ['blue', 'green', 'red']

x = np.arange(len(regimenes))
width = 0.35

ax3.bar(x - width/2, alphas_teoricos, width, label='Teórico', color='gray', alpha=0.5)
ax3.bar(x + width/2, alphas_estimados, width, label='Simulado', color=colores)

ax3.set_ylabel('Exponente α')
ax3.set_title('Comparación de α: Teórico vs Simulado')
ax3.set_xticks(x)
ax3.set_xticklabels(regimenes)
ax3.legend()
ax3.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('results/graficos/validacion_comparacion_alphas.png', dpi=150)
plt.close(fig3)
print("   ✅ Gráfico de barras guardado: results/graficos/validacion_comparacion_alphas.png")

# ============================================================================
# RESUMEN FINAL
# ============================================================================

print("\n" + "="*70)
print("RESUMEN FINAL")
print("="*70)

if alpha_sub is not None:
    print(f"📊 Subdifusión:     α_sim = {alpha_sub:.3f}  |  α_teo = 0.500  |  Error = {error_sub_pct:.1f}%")
if alpha_norm is not None:
    print(f"📊 Difusión Normal: α_sim = {alpha_norm:.3f}  |  α_teo = 1.000  |  Error = {error_norm_pct:.1f}%")
if alpha_super is not None:
    print(f"📊 Superdifusión:   α_sim = {alpha_super:.3f}  |  α_teo = {2/1.5:.3f}  |  Error = {error_super_pct:.1f}%")

print("\n" + "="*70)
print("Archivos generados:")
print("  - results/graficos/validacion_msd_lineal.png")
print("  - results/graficos/validacion_msd_loglog.png")
print("  - results/graficos/validacion_comparacion_alphas.png")
print("="*70)