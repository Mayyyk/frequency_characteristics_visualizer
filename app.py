import streamlit as st
import matplotlib.pyplot as plt
from control import tf, nyquist_plot, bode_plot
import numpy as np


# --- Konfiguracja strony ---
st.set_page_config(layout="wide", page_title="Wizualizator Charakterystyk")
st.title("📈 Wizualizator Charakterystyk Częstotliwościowych")
st.write("Wprowadź współczynniki transmitancji $G(s)$, aby zobaczyć wykresy Nyquista i Bodego.")

# --- Funkcja pomocnicza do parsowania wejścia ---
def parse_coeffs(coeff_str):
    """Konwertuje string '1, 2, 3' na listę float [1.0, 2.0, 3.0]"""
    try:
        return [float(c.strip()) for c in coeff_str.split(',')]
    except ValueError:
        return None

# --- Panel boczny (Sidebar) do wprowadzania danych ---
st.sidebar.header("Parametry Transmitancji $G(s)$")

EXAMPLES = {
    "G(s) = (s+2) / (s^2+3s+2)": ("1, 2", "1, 3, 2"),
    "G(s) = 1 / (2s^3+s^2)": ("1", "2, 1, 0, 0"),
    "G(s) = (s+2) / (s^2+3s)": ("1, 2", "1, 3, 0"),
    "G(s) = 5s / (s^2+3s+2)": ("5, 0", "1, 3, 2"),
    "G(s) = (10s^2+10s) / (s^2+10.1s+1)": ("10, 10, 0", "1, 10.1, 1")
}

def load_example():
    selected_key = st.session_state.example_select
    
    if selected_key in EXAMPLES:
        num_str, den_str = EXAMPLES[selected_key]

    st.session_state.num_input = num_str
    st.session_state.den_input = den_str

if 'num_input' not in st.session_state:
    st.session_state.num_input = "1, 2"
if 'den_input' not in st.session_state:
    st.session_state.den_input = "1, 3, 2"

st.sidebar.selectbox(
    "Load examples from list:",
    options=EXAMPLES.keys(),
    key="example_select",
    on_change=load_example
)


st.sidebar.markdown("----")
st.sidebar.markdown(r"Wpisz współczynniki wielomianów oddzielone przecinkami.")

num_str = st.sidebar.text_input("Współczynniki licznika (L)", key='num_input')
den_str = st.sidebar.text_input("Współczynniki mianownika (M)", key='den_input')

# --- Przetwarzanie i logika ---
num_coeffs = parse_coeffs(num_str)
den_coeffs = parse_coeffs(den_str)

if num_coeffs and den_coeffs:
    try:
        # 1. Utwórz obiekt transmitancji
        system = tf(num_coeffs, den_coeffs)
        st.sidebar.success("Transmitancja wczytana!")
        st.sidebar.latex(r"G(s) = \frac{" + num_str.replace(",", "s + ").replace("s", "s^" ,1) + r"}{" + den_str.replace(",", "s + ") + r"}") # Uproszczone wyświetlanie
        
        # --- Układ strony (dwie kolumny) ---
        col1, col2 = st.columns(2)

        # --- 2. Wykres Nyquista ---
        with col1:
            st.subheader("Wykres Nyquista")
            fig_nyquist, ax_nyquist = plt.subplots()
            nyquist_plot(system, plot=True, ax=ax_nyquist)
            st.pyplot(fig_nyquist)

        # --- 3. Wykresy Bodego ---
        with col2:
            st.subheader("Wykresy Bodego")
            # control.bode_plot domyślnie tworzy 2 wykresy (Amplituda, Faza)
            # Zwraca listę osi (axes)
            mag, phase_rad, omega = bode_plot(system, plot=False)# if plot=False, it returns parameters so 2 seperate plots can be drawn
            phase_deg = np.rad2deg(phase_rad)
            mag_db = 20*np.log10(mag)
            fig_bode, (ax_mag, ax_phase) = plt.subplots(2, 1) # Tworzymy figurę z 2 subplotami

            ax_mag.semilogx(omega, mag_db)
            ax_mag.set_ylabel("Amplituda (dB)")
            ax_phase.set_xlabel("Częstotliwość (rad/s)")
            ax_mag.grid(True)

            ax_phase.semilogx(omega, phase_deg)
            ax_phase.set_ylabel("Faza (deg)")
            ax_phase.set_xlabel("Częstotliwość (rad/s)")
            ax_phase.grid(True)
            
            # Poprawiamy czytelność
            fig_bode.tight_layout() 
            st.pyplot(fig_bode)

    except Exception as e:
        st.error(f"Wystąpił błąd podczas tworzenia wykresów: {e}")
else:
    st.error("Błędny format współczynników. Użyj liczb oddzielonych przecinkami.")