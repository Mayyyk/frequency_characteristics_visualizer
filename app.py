import streamlit as st
import matplotlib.pyplot as plt
from control import tf, nyquist_plot, bode_plot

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
st.sidebar.markdown(r"Wpisz współczynniki wielomianów oddzielone przecinkami.")
st.sidebar.markdown(r"Przykład dla $G(s) = \frac{s + 2}{s^2 + 3s + 2}$:")
st.sidebar.markdown(r"* Licznik: `1, 2`")
st.sidebar.markdown(r"* Mianownik: `1, 3, 2`")

# --- Wejścia użytkownika ---
num_str = st.sidebar.text_input("Współczynniki licznika (L)", "1, 2")
den_str = st.sidebar.text_input("Współczynniki mianownika (M)", "1, 3, 2")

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
            fig_bode, axes_bode = plt.subplots(2, 1) # Tworzymy figurę z 2 subplotami
            mag, phase, omega = bode_plot(system, plot=True, axes=axes_bode) # if plot=False, it returns parameters so 2 seperate plots can be drawn
            
            # Poprawiamy czytelność
            fig_bode.tight_layout() 
            st.pyplot(fig_bode)

    except Exception as e:
        st.error(f"Wystąpił błąd podczas tworzenia wykresów: {e}")
else:
    st.error("Błędny format współczynników. Użyj liczb oddzielonych przecinkami.")