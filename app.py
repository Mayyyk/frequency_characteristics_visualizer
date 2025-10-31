import streamlit as st
import matplotlib.pyplot as plt
from control import tf, zpk, nyquist_plot, bode_plot
import numpy as np

# --- Page Configuration ---
# Set the page layout to wide and define a title.
st.set_page_config(layout="wide", page_title="Frequency Response Visualizer")
st.title("📈 Frequency Response Visualizer")
st.write("Enter transfer function parameters $G(s)$ to see its Nyquist and Bode plots.")

# --- Helper Functions for Parsing Input ---

def parse_coeffs(coeff_str):
    """
    Converts a comma-separated string (e.g., '1, 2, 3') into a list of floats [1.0, 2.0, 3.0].
    Handles empty strings correctly, which is vital for ZPK mode (e.g., no zeros).
    """
    if not coeff_str:
        return []
    try:
        # Split the string by commas, strip whitespace from each part, and convert to float.
        return [float(c.strip()) for c in coeff_str.split(',')]
    except (ValueError, AttributeError):
        # If conversion fails (e.g., "a, b"), return None to signal an error.
        return None

def parse_gain(gain_str):
    """Converts a gain string (e.g., '10.5') into a single float."""
    try:
        return float(gain_str)
    except (ValueError, TypeError):
        # If conversion fails, return None.
        return None

# --- Sidebar (User Input Panel) ---
st.sidebar.header("Transfer Function $G(s)$ Parameters")

# --- EXAMPLES DICTIONARY ---
# Define a set of examples for the user to load.
# Format: "Display Name": (mode, num_str, den_str, z_str, p_str, k_str)
EXAMPLES = {
    "G(s) = (s+2) / (s^2+3s+2)": ("Polynomial", "1, 2", "1, 3, 2", "", "", ""),
    "G(s) = 1 / (2s^3+s^2)": ("Polynomial", "1", "2, 1, 0, 0", "", "", ""),
    "G(s) = (10s^2+10s) / (s^2+10.1s+1)": ("Polynomial", "10, 10, 0", "1, 10.1, 1", "", "", ""),
    "G(s) = 1 / (s^2+2s+1)": ("Polynomial", "1", "1, 2, 1", "", "", ""),
}

# --- HOW streamlit.session_state WORKS ---
#
# 1. `st.session_state` is a Python dictionary that Streamlit preserves between app re-runs.
# 2. When a user interacts (clicks, types), Streamlit re-runs this *entire script* from top to bottom.
# 3. `session_state` is the *only* way to remember what the user's inputs were.
#
# 4. `key="my_key"` in a widget (like st.text_input) creates a *two-way binding*:
#    - It stores the widget's value in `st.session_state.my_key`.
#    - On the next re-run, it sets the widget's default value *from* `st.session_state.my_key`.
#    - This is why we *don't* need to set `value=...` manually. `key=` handles it.
#
# 5. `on_change=my_function` in a widget tells Streamlit:
#    - "When this widget's value changes, run `my_function()` *first*."
#    - After `my_function()` finishes, Streamlit re-runs the whole script.
#
# --- END OF EXPLANATION ---


# --- Example Loading Function (Callback) ---
def load_example():
    """
    This function is a 'callback'. It's called *only* when the 'example_select' dropdown changes.
    Its job is to update the session_state with the data from the chosen example.
    """
    # Get the name of the example the user selected.
    selected_key = st.session_state.example_select
    
    if selected_key in EXAMPLES:
        # Retrieve all parameters for that example.
        mode, num, den, z, p, k = EXAMPLES[selected_key]
        
        # Update all corresponding session_state variables.
        # This will automatically change the values in the text boxes on the next script re-run.
        st.session_state.input_mode = mode
        st.session_state.num_input = num
        st.session_state.den_input = den
        st.session_state.zpk_z = z
        st.session_state.zpk_p = p
        st.session_state.zpk_k = k

# --- Initialize session_state (if it doesn't exist) ---
# This runs *once* at the beginning of the user's session.
if 'input_mode' not in st.session_state:
    st.session_state.input_mode = "Polynomial"
    st.session_state.num_input = "1, 2"
    st.session_state.den_input = "1, 3, 2"
    st.session_state.zpk_z = ""
    st.session_state.zpk_p = "-1"
    st.session_state.zpk_k = "10"

# --- Sidebar Widget: Example Selector ---
st.sidebar.selectbox(
    "Load example:",
    options=EXAMPLES.keys(),
    key="example_select",   # Binds this to st.session_state.example_select
    on_change=load_example  # Calls our function when changed.
)

st.sidebar.markdown("---")

# --- Sidebar Widget: Input Mode Selector ---
st.sidebar.subheader("Data Entry Mode")
st.sidebar.radio(
    "Choose format:",
    ["Polynomial", "ZPK (Zero-Pole-Gain)"],
    key='input_mode', # Binds this to st.session_state.input_mode
    label_visibility="collapsed"
)

system = None # Initialize the system variable

# --- Dynamic UI: Show different inputs based on the selected mode ---
if st.session_state.input_mode == "Polynomial":
    st.sidebar.markdown(r"Enter coefficients separated by commas (e.g., `1, 2, 3` for $s^2 + 2s + 3$).")
    
    # We only need `key=`. Streamlit handles the value parameter automatically.
    num_str = st.sidebar.text_input("Numerator $L(s)$", key='num_input')
    den_str = st.sidebar.text_input("Denominator $M(s)$", key='den_input')
    
    num_coeffs = parse_coeffs(num_str)
    den_coeffs = parse_coeffs(den_str)
    
    if num_coeffs is not None and den_coeffs is not None:
        if not den_coeffs: # Denominator cannot be empty
             st.sidebar.error("Denominator cannot be empty.")
        else:
            # Create the transfer function object
            system = tf(num_coeffs, den_coeffs)
    else:
        st.sidebar.error("Invalid coefficient format. Use numbers separated by commas.")

elif st.session_state.input_mode == "ZPK (Zero-Pole-Gain)":
    st.sidebar.markdown(r"Enter zeros, poles (comma-separated), and gain.")
    
    # These inputs are bound to their *own* session_state keys.
    zpk_z_str = st.sidebar.text_input("Zeros (Z)", key='zpk_z')
    zpk_p_str = st.sidebar.text_input("Poles (P)", key='zpk_p')
    zpk_k_str = st.sidebar.text_input("Gain (K)", key='zpk_k')

    zeros = parse_coeffs(zpk_z_str) # Handles empty string "" -> []
    poles = parse_coeffs(zpk_p_str)
    gain = parse_gain(zpk_k_str)

    # Check if all parsing was successful
    if zeros is not None and poles is not None and gain is not None:
        # Create the system using zpk
        system = zpk(zeros, poles, gain)
    else:
        st.sidebar.error("Invalid ZPK format. Check your inputs.")

# --- Plotting Logic ---
# This block runs *only if* the 'system' object was successfully created in one of the blocks above.
if system:
    st.sidebar.success("Transfer function loaded successfully!")
    
    # --- Create Tabs for output ---
    tab1, tab2 = st.tabs(["Plots", "Converter (Polynomial <-> ZPK)"])
    
    # --- Tab 1: Plots ---
    with tab1:
        try:
            # --- Create two columns for plots ---
            col1, col2 = st.columns(2)

            # --- Plot 1: Nyquist ---
            with col1:
                st.subheader("Nyquist Plot")
                fig_nyquist, ax_nyquist = plt.subplots()
                nyquist_plot(system, plot=True, ax=ax_nyquist)
                ax_nyquist.grid(True)
                st.pyplot(fig_nyquist)

            # --- Plot 2: Bode (Manual Method) ---
            with col2:
                st.subheader("Bode Plots")
                # Get the raw data instead of plotting automatically
                mag, phase_rad, omega = bode_plot(system, plot=False)
                
                # Convert to dB and degrees
                mag_db = 20 * np.log10(mag)
                phase_deg = np.rad2deg(phase_rad)
                
                # Create a figure with 2 subplots (one above the other)
                fig_bode, (ax_mag, ax_phase) = plt.subplots(2, 1, sharex=True) # sharex=True links x-axes

                # Magnitude plot
                ax_mag.semilogx(omega, mag_db) # Use log scale for frequency (x-axis)
                ax_mag.set_ylabel("Magnitude (dB)")
                ax_mag.grid(True, which='both')

                # Phase plot
                ax_phase.semilogx(omega, phase_deg)
                ax_phase.set_ylabel("Phase (deg)")
                ax_phase.set_xlabel("Frequency (rad/s)")
                ax_phase.grid(True, which='both')
                
                fig_bode.tight_layout() # Prevents labels from overlapping
                st.pyplot(fig_bode)

        except Exception as e:
            st.error(f"An error occurred while plotting: {e}")
            st.error("Tip: Ensure the denominator has a degree at least as high as the numerator.")
    
    with tab2:
        st.subheader("Coming soon...")
        # st.subheader("Equivalent Representations")
        # st.write("This shows the two equivalent mathematical forms for the currently loaded system.")
        # st.markdown("---")
        
        # try:
        #     # --- Polynomial Form ---
        #     st.markdown("### Polynomial Form")
            
        #     if type(system).__name__ == 'TransferFunction':
        #         st.text(str(system)) # It's already TF, just print it
        #     else:
        #         st.text(str(tf(system))) # It's ZPK, so convert it

        #     # --- ZPK Form ---
        #     st.markdown("### ZPK (Zero-Pole-Gain) Form")
        #     # --- LOGIC FIX V3 ---
        #     # We check the object's class name as a string.
        #     if type(system).__name__ == 'ZeroPoleGain':
        #         st.text(str(system)) # It's already ZPK, just print it
        #     else:
        #         st.text(str(zpk(system))) # It's TF, so convert it
                
        # except Exception as e:
        #     st.error(f"Error during conversion: {e}")
else:
    # If 'system' is None (due to parse error or empty fields)
    st.info("Please enter valid transfer function parameters in the sidebar to generate plots.")


# --- Static Sidebar Content: Cheat Sheet ---
st.sidebar.markdown("---")
st.sidebar.subheader("Basic Linear Objects")

st.sidebar.markdown(r"**Integrating:**")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; $G(s) = \frac{k}{s}$")

st.sidebar.markdown(r"**Differentiating (ideal):**")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; $G(s) = ks$")

st.sidebar.markdown(r"**1st Order Inertial:**")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; Time-Constant: $G(s) = \frac{k}{Ts + 1}$")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; Polynomial/ZPK: $G(s) = \frac{k/T}{s + 1/T}$")

st.sidebar.markdown(r"**2nd Order Inertial (non-oscillating):**")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; Time-Constant: $G(s) = \frac{k}{(T_1s + 1)(T_2s + 1)}$")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; Polynomial/ZPK: $G(s) = \frac{k'}{(s-p_1)(s-p_2)}$")

st.sidebar.markdown(r"**2nd Order Oscillating:**")
st.sidebar.markdown(r"&nbsp;&nbsp;&nbsp; Polynomial: $G(s) = \frac{k\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$")

