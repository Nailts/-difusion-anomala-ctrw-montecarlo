# scripts/graficar_convergencia.py
import numpy as np
import matplotlib.pyplot as plt

# Datos simulados (reemplazar con resultados reales de múltiples ejecuciones)
N_tray = np.array([1000, 5000, 10000, 20000, 50000])
error_sub = np.array([0.15, 0.08, 0.05, 0.03, 0.015])  # Ejemplo
error_norm = np.array([0.12, 0.06, 0.04, 0.025, 0.012])
error_super = np.array([0.30, 0.18, 0.12, 0.08, 0.05])

fig, ax = plt.subplots(figsize=(10, 6))
ax.loglog(N_tray, error_sub, 'bo-', label='Subdifusión (α=0.5)', linewidth=2, markersize=8)
ax.loglog(N_tray, error_norm, 'gs-', label='Difusión Normal (α=1.0)', linewidth=2, markersize=8)
ax.loglog(N_tray, error_super, 'r^-', label='Superdifusión (β=1.5)', linewidth=2, markersize=8)

# Línea de referencia 1/√N
N_ref = np.array([1000, 50000])
error_ref = 0.5 * (N_ref / 1000) ** (-0.5)
ax.loglog(N_ref, error_ref, 'k--', label='Referencia ∝ 1/√N', linewidth=1.5)

ax.set_xlabel('Número de trayectorias (N)')
ax.set_ylabel('Error en α')
ax.set_title('Convergencia del estimador α con el número de trayectorias')
ax.legend()
ax.grid(True, alpha=0.3, which='both')
plt.tight_layout()
plt.savefig('results/graficos/convergencia.png', dpi=150)
plt.close()
print("✅ convergencia.png")