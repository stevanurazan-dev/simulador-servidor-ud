import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.stats import poisson

# Configuración de página estática e independiente
st.set_page_config(page_title="Servidor Estocástico", layout="centered")

st.title("⏳ Laboratorio Interactivo: Dualidad Poisson-Exponencial")
st.markdown("### Universidad Distrital Francisco José de Caldas")
st.markdown("---")

# 1. Entrada de datos estrictamente en la barra lateral
st.sidebar.header("⚙️ Configuración del Servidor")
beta_input = st.sidebar.slider("Tiempo promedio entre peticiones (β en minutos)", 0.1, 5.0, 0.5, 0.1)
t_input = st.sidebar.slider("Intervalo de tiempo a evaluar (t en minutos)", 1.0, 20.0, 4.0, 0.5)

# 2. Cálculos matemáticos puros (Cero interacción con el DOM del navegador)
lambda_calc = 1.0 / beta_input
mu_calc = lambda_calc * t_input
prob_cero = float(poisson.pmf(0, mu_calc))

# --- SECCIÓN 1: INFORME ANALÍTICO ---
st.subheader("1. Solución Teórica")
st.write(f"• Tasa de arribo ($\lambda = 1/\\beta$): **{lambda_calc:.2f}** peticiones por minuto.")
st.write(f"• Eventos promedio esperados en {t_input} min ($\lambda \cdot t$): **{mu_calc:.2f}** peticiones.")

# Tarjeta de datos fija
st.info(f"Probabilidad de que NO llegue ninguna petición (k = 0) en {t_input} minutos: **{prob_cero:.6f}** (Equivalente al **{prob_cero*100:.4f}%**)")

# --- SECCIÓN 2: GRÁFICO DE DISTRIBUCIÓN ---
st.subheader("2. Comportamiento del Conteo (Poisson)")

k_max = int(max(10, mu_calc + 4 * np.sqrt(mu_calc)))
k_axis = np.arange(0, k_max)
poisson_values = poisson.pmf(k_axis, mu_calc)

fig_poisson = go.Figure()
fig_poisson.add_trace(go.Bar(
    x=k_axis, 
    y=poisson_values, 
    marker_color='#1f77b4',
    name='PMF Poisson'
))
fig_poisson.update_layout(
    xaxis=dict(title="Número de peticiones en el intervalo (k)", tickmode='linear'),
    yaxis=dict(title="Probabilidad"),
    margin=dict(l=40, r=40, t=20, b=40),
    height=320
)
st.plotly_chart(fig_poisson, use_container_width=True)

# --- SECCIÓN 3: EXPERIMENTO ESTOCÁSTICO ---
st.subheader("3. Simulación de Eventos Exponenciales")
st.markdown("Al hacer clic, se simula el comportamiento real del tráfico usando intervalos de tiempo aleatorios basados en la función de densidad exponencial $f(t) = \lambda e^{-\lambda t}$:")

if st.button("🚀 Ejecutar Simulación en Tiempo Real"):
    # Simulación de arribos acumulados
    intervalos_aleatorios = np.random.exponential(beta_input, size=500)
    linea_tiempo_arribos = np.cumsum(intervalos_aleatorios)
    
    # Filtrado de eventos dentro del rango establecido por el usuario
    eventos_filtrados = linea_tiempo_arribos[linea_tiempo_arribos <= t_input]
    conteo_final = len(eventos_filtrados)
    
    st.success(f"¡Simulación finalizada! El servidor registró exactamente **{conteo_final} peticiones** durante los {t_input} minutos evaluados.")
    
    # Renderizado del gráfico de la línea de tiempo de eventos
    fig_linea = go.Figure()
    # Eje base horizontal
    fig_linea.add_trace(go.Scatter(x=[0, t_input], y=[0, 0], mode='lines', line=dict(color='black', width=3), showlegend=False))
    
    if conteo_final > 0:
        fig_linea.add_trace(go.Scatter(
            x=eventos_filtrados, 
            y=[0]*conteo_final, 
            mode='markers', 
            marker=dict(color='red', size=14, symbol='line-ns-open', line_width=3), 
            name='Arribos'
        ))
        
    fig_linea.update_layout(
        xaxis=dict(title="Línea de Tiempo (Minutos)", range=[-0.1, t_input + 0.1]),
        yaxis=dict(showticklabels=False, showgrid=False, range=[-1, 1]),
        height=160,
        margin=dict(l=40, r=40, t=10, b=40)
    )
    st.plotly_chart(fig_linea, use_container_width=True)