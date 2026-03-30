import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# 1. CONFIGURACIÓN DE PÁGINA - NIVEL ÉLITE
st.set_page_config(page_title="Tresca Design Space | Mauricio Riquelme", layout="wide", page_icon="📐")

st.title("🛡️ Visualizador de Estados Tensionales: Criterio de Tresca")
st.caption("Director de Proyectos Estructurales EIRL | Análisis de Tensión Cortante Máxima")
st.markdown("---")

# --- SIDEBAR: PARÁMETROS DE INGENIERÍA ---
with st.sidebar:
    st.header("⚙️ Parámetros de Diseño")
    fy = st.number_input("Tensión de Fluencia $F_y$ [MPa]", value=250, step=10)
    phi = st.slider("Factor $\phi$ (LRFD)", 0.7, 1.0, 0.9, help="Factor de reducción de resistencia")
    omega = st.slider("Factor $\Omega$ (ASD)", 1.5, 2.5, 1.67, help="Factor de seguridad admisible")

    st.markdown("---")
    st.header("🎭 Estado de Tensión Local")
    sx = st.slider("$\sigma_x$ [MPa]", -fy, fy, 100)
    sy = st.slider("$\sigma_y$ [MPa]", -fy, fy, 50)
    txy = st.slider(r"$\tau_{xy}$ [MPa]", -150, 150, 30)

# --- MOTOR DE CÁLCULO GEOMÉTRICO ---
def get_principal_stresses(sx, sy, txy):
    center = (sx + sy) / 2
    radius = np.sqrt(((sx - sy) / 2)**2 + txy**2)
    return center + radius, center - radius

s1, s2 = get_principal_stresses(sx, sy, txy)

# Criterio de Tresca: max(|s1-s2|, |s1|, |s2|)
tresca_val = max(abs(s1 - s2), abs(s1), abs(s2))

# --- INTERFAZ DE RESULTADOS ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Análisis del Tensor")
    st.latex(rf"\sigma_1 = {s1:.2f} \text{{ MPa}}")
    st.latex(rf"\sigma_2 = {s2:.2f} \text{{ MPa}}")
    st.latex(rf"\tau_{{max}} = \frac{{\sigma_1 - \sigma_2}}{2} = {abs(s1-s2)/2:.2f} \text{{ MPa}}")
    
    st.markdown("---")
    # Ratios de Utilización (UR)
    ur_asd = tresca_val / (fy / omega)
    ur_lrfd = (tresca_val * 1.4) / (phi * fy) # Factor de carga 1.4 según NCh
    
    st.metric("Ratio de Utilización ASD (Tresca)", f"{ur_asd:.3f}", delta=f"{ur_asd-1:.3f}", delta_color="inverse")
    st.metric("Ratio de Utilización LRFD (Tresca)", f"{ur_lrfd:.3f}", delta=f"{ur_lrfd-1:.3f}", delta_color="inverse")

    if ur_asd > 1 or ur_lrfd > 1:
        st.error("⚠️ ESTADO CRÍTICO: Excede Hexágono de Tresca")
    else:
        st.success("✅ DISEÑO SEGURO: Dentro del límite elástico")

with col2:
    # --- GRÁFICO DEL HEXÁGONO DE TRESCA ---
    fig, ax = plt.subplots(figsize=(8, 8))
    
    def plot_tresca_hexagon(limit, color, label, alpha=0):
        # Vértices del hexágono de Tresca en el plano sigma_1, sigma_2
        v = np.array([
            [limit, 0], [limit, limit], [0, limit],
            [-limit, 0], [-limit, -limit], [0, -limit], [limit, 0]
        ])
        ax.plot(v[:,0], v[:,1], color, label=label, lw=2)
        if alpha > 0:
            ax.fill(v[:,0], v[:,1], color=color[0], alpha=alpha)

    # Dibujo de límites
    plot_tresca_hexagon(fy, 'k--', 'Fluencia Nominal $F_y$')
    plot_tresca_hexagon(fy * phi, 'r-', f'Límite LRFD ($\phi={phi}$)', 0.05)
    plot_tresca_hexagon(fy / omega, 'b-', f'Límite ASD ($\Omega={omega}$)', 0.1)

    # Vector del estado actual
    ax.quiver(0, 0, s1, s2, angles='xy', scale_units='xy', scale=1, color='navy', label='Estado Actual', zorder=5)
    ax.scatter(s1, s2, color='navy', s=50, zorder=6)

    # Estética de Ingeniería
    ax.set_aspect('equal')
    ax.set_xlim(-fy*1.3, fy*1.3)
    ax.set_ylim(-fy*1.3, fy*1.3)
    ax.axhline(0, color='black', lw=1, alpha=0.5)
    ax.axvline(0, color='black', lw=1, alpha=0.5)
    ax.grid(True, alpha=0.3, ls=':')
    ax.set_xlabel("$\sigma_1$ [MPa]", loc='right')
    ax.set_ylabel("$\sigma_2$ [MPa]", loc='top')
    ax.legend(loc='lower left', fontsize='small')
    ax.set_title("Espacio de Tensiones Principales (Tresca - Hexágono de Fluencia)")
    
    st.pyplot(fig)

st.divider()
st.caption("Algorithm-Aided Engineering | Mauricio Riquelme - Proyectos Estructurales EIRL")