# Frequency Response Visualizer

Interactive visualization platform for analyzing linear time-invariant systems through Nyquist and Bode plots in real-time.

---

## 📸 Demo

[streamlit-app-2026-01-18-12-56-16.webm](https://github.com/user-attachments/assets/3f8eaf53-b984-460b-a7c2-31af480d5cc1)

---

## About

This application provides a hands-on visualization environment for understanding frequency-domain characteristics of control systems and transfer functions. It models linear time-invariant (LTI) systems through both polynomial and zero-pole-gain representations, generating Nyquist diagrams alongside Bode magnitude and phase plots. The tool supports rapid prototyping of controller designs and enables immediate visual feedback for stability analysis—critical concepts in control theory and systems engineering.

**Problem it solves:** Engineers and students need to quickly visualize how transfer functions behave in the frequency domain without writing custom plotting scripts. This tool bridges theoretical transfer function models and practical frequency response analysis by providing instant plot generation and multiple input formats.

---

## 🛠️ Tech Stack

- **Python 3.x** – Core runtime
- **Streamlit** – Interactive web interface
- **python-control** – Control systems modeling and frequency response computation
- **NumPy** – Numerical computation backend
- **Matplotlib** – Plot rendering engine

---

## ✨ Key Features

- **Dual Input Modes** – Define transfer functions using polynomial coefficients or zero-pole-gain triplets with seamless switching
- **Real-Time Plot Generation** – Nyquist and Bode plots (magnitude/phase) update immediately as parameters change
- **Preset Examples Library** – Preloaded common systems (integrators, first-order, second-order oscillatory) for quick experimentation
- **Session Persistence** – Configuration state preserved across interactions using Streamlit session management

---

## 🚀 Installation & Usage

**Install dependencies:**

```bash
git clone https://github.com/mayyyk/frequency_characteristics_visualizer.git
cd frequency_characteristics_visualizer
python3 -m venv venv
source venv/bin/activate
pip install streamlit matplotlib control numpy
```

**Run the application:**

```bash
streamlit run app.py
```

The app will launch in your default browser. Use the sidebar to select polynomial or ZPK mode, enter transfer function parameters (comma-separated), and observe frequency response plots in real-time. 

**Example inputs:**
- Polynomial:  Numerator `1, 2` | Denominator `1, 3, 2` → G(s) = (s+2)/(s²+3s+2)
- ZPK: Zeros `-2` | Poles `-1, -2` | Gain `1`

---

## 📖 Use Cases

- Stability margin assessment for controller design validation
- Educational demonstrations of Nyquist and Bode analysis techniques
- Rapid prototyping of filter and compensator frequency responses
- Comparative analysis of different transfer function representations

---

**Built for control engineers who need to see stability at a glance.**

---

**License**: MIT
**Author**: [@mayyyk](https://github.com/mayyyk)
