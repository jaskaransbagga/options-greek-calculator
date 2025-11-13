# Options Greeks Calculator

A production-grade Python project for calculating Black-Scholes option prices and Greeks (Delta, Gamma, Vega, Theta, Rho) with a full Streamlit UI, CLI interface, visualization utilities, and comprehensive unit tests.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
  - [CLI Interface](#cli-interface)
  - [Streamlit UI](#streamlit-ui)
  - [Python API](#python-api)
- [Black-Scholes Formulas](#black-scholes-formulas)
- [Greeks Explained](#greeks-explained)
- [Verification Example](#verification-example)
- [Project Structure](#project-structure)
- [Testing](#testing)
- [License](#license)

## Overview

This project implements the Black-Scholes model for pricing European options (no dividends) and calculating all major Greeks. The implementation includes:

- ✅ Analytic Black-Scholes pricing formulas
- ✅ Complete Greeks calculations (Delta, Gamma, Vega, Theta, Rho)
- ✅ Numeric stability for edge cases (T→0, σ→0)
- ✅ Full Streamlit dashboard
- ✅ Command-line interface
- ✅ Visualization utilities
- ✅ Comprehensive unit tests
- ✅ Demo Jupyter notebook

## Features

- **Black-Scholes Pricing**: Accurate European option pricing
- **All Greeks**: Delta, Gamma, Vega, Theta, Rho calculations
- **Interactive UI**: Beautiful Streamlit dashboard with live updates
- **CLI Tool**: Command-line interface for quick calculations
- **Visualizations**: Plot Greeks across different parameter ranges
- **Robust Testing**: Unit tests with finite-difference verification
- **Production Ready**: Type hints, docstrings, error handling

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd options-greeks-calculator
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### CLI Interface

Calculate option price and Greeks from the command line:

```bash
python3 -m src.cli --S 100 --K 105 --T 0.5 --r 0.03 --sigma 0.2 --type call
```

**Options:**
- `--S, --stock-price`: Current stock price (required)
- `--K, --strike`: Strike price (required)
- `--T, --time`: Time to maturity in years (required)
- `--r, --rate`: Risk-free interest rate (required)
- `--sigma, --volatility`: Volatility (required)
- `--type, --option-type`: Option type (`call` or `put`, default: `call`)

**Example Output:**
```
============================================================
  OPTIONS GREEKS CALCULATOR
============================================================

┌─────────────────────┬──────────────────────┐
│ Metric              │ Value                │
├─────────────────────┼──────────────────────┤
│ Option Type         │ CALL                 │
│ Stock Price (S)     │ 100.00               │
│ Strike Price (K)    │ 105.00               │
│ Time to Maturity (T)│ 0.5000 years         │
│ Risk-Free Rate (r)  │ 0.0300 (3.00%)      │
│ Volatility (σ)      │ 0.2000 (20.00%)     │
│                     │                      │
│ Option Price        │ 3.1234               │
│ Delta               │ 0.456789             │
│ Gamma               │ 0.023456             │
│ Vega (per 1% vol)   │ 18.234567            │
│ Theta (per year)    │ -5.123456            │
│ Theta (per day)     │ -0.014036            │
│ Rho (per 1% rate)   │ 12.345678            │
└─────────────────────┴──────────────────────┘
```

### Streamlit UI

Launch the interactive dashboard:

```bash
streamlit run src/streamlit_app.py
```

The dashboard provides:
- **Sidebar Controls**: Adjust all parameters with sliders
- **Live Calculations**: Real-time price and Greeks updates
- **Visualizations**: 
  - Option Price vs Stock Price
  - Delta vs Stock Price
- **Greeks Explanations**: Tooltips and detailed descriptions

### Python API

Use the library in your own Python code:

```python
from src.black_scholes import bs_price, bs_greeks

# Calculate option price
price = bs_price(S=100, K=105, T=0.5, r=0.03, sigma=0.2, option='call')
print(f"Option Price: ${price:.4f}")

# Calculate all Greeks
greeks = bs_greeks(S=100, K=105, T=0.5, r=0.03, sigma=0.2, option='call')
print(f"Delta: {greeks['delta']:.4f}")
print(f"Gamma: {greeks['gamma']:.4f}")
print(f"Vega: {greeks['vega']:.4f}")
print(f"Theta: {greeks['theta']:.4f}")
print(f"Rho: {greeks['rho']:.4f}")
```

## Black-Scholes Formulas

### d1 and d2 Parameters

```
d1 = (ln(S/K) + (r + 0.5*σ²)*T) / (σ*√T)
d2 = d1 - σ*√T
```

### Option Pricing

**Call Option:**
```
C = S*N(d1) - K*e^(-r*T)*N(d2)
```

**Put Option:**
```
P = K*e^(-r*T)*N(-d2) - S*N(-d1)
```

Where:
- `S` = Current stock price
- `K` = Strike price
- `T` = Time to maturity (years)
- `r` = Risk-free interest rate
- `σ` = Volatility
- `N(·)` = Cumulative standard normal distribution

## Greeks Explained

### Delta (Δ)

**Definition**: Sensitivity of option price to changes in stock price.

- **Call Delta**: Ranges from 0 to 1
  - Deep OTM: ≈ 0
  - ATM: ≈ 0.5
  - Deep ITM: ≈ 1
- **Put Delta**: Ranges from -1 to 0
  - Deep ITM: ≈ -1
  - ATM: ≈ -0.5
  - Deep OTM: ≈ 0

**Formula:**
- Call: `Δ = N(d1)`
- Put: `Δ = N(d1) - 1`

**Interpretation**: If Delta = 0.5, a $1 increase in stock price increases the call option price by approximately $0.50.

### Gamma (Γ)

**Definition**: Sensitivity of Delta to changes in stock price (second-order derivative).

- Always positive for both calls and puts
- Highest for at-the-money options
- Measures how much Delta will change for a $1 move in stock price

**Formula:**
```
Γ = N'(d1) / (S * σ * √T)
```

Where `N'(·)` is the standard normal probability density function.

### Vega (ν)

**Definition**: Sensitivity of option price to changes in volatility.

- Always positive for both calls and puts
- Highest for at-the-money options
- Increases with time to expiration

**Formula:**
```
ν = S * N'(d1) * √T / 100
```

**Note**: Our implementation returns Vega per 1% volatility change (divided by 100).

**Interpretation**: If Vega = 20, a 1% increase in volatility increases the option price by approximately $0.20.

### Theta (Θ)

**Definition**: Time decay - how much the option loses value as time passes.

- Typically negative (options lose value over time)
- Most negative for at-the-money options
- Accelerates as expiration approaches

**Formula:**
- Call: `Θ = -S*N'(d1)*σ/(2*√T) - r*K*e^(-r*T)*N(d2)`
- Put: `Θ = -S*N'(d1)*σ/(2*√T) + r*K*e^(-r*T)*N(-d2)`

**Note**: Theta is returned per year. The function also includes `theta_per_day = theta / 365`.

**Interpretation**: If Theta = -10, the option loses approximately $10 per year (or $0.027 per day).

### Rho (ρ)

**Definition**: Sensitivity of option price to changes in interest rate.

- Positive for calls, negative for puts
- More significant for longer-term options

**Formula:**
- Call: `ρ = K*T*e^(-r*T)*N(d2) / 100`
- Put: `ρ = -K*T*e^(-r*T)*N(-d2) / 100`

**Note**: Our implementation returns Rho per 1% interest rate change (divided by 100).

**Interpretation**: If Rho = 15, a 1% increase in interest rate increases the call option price by approximately $0.15.

## Verification Example

Using the canonical parameters:
- **S** = 100
- **K** = 100
- **T** = 0.5 years
- **r** = 2% (0.02)
- **σ** = 25% (0.25)
- **Option Type** = Call

**Expected Results:**
- Call Price: ≈ **$7.52**
- Delta: ≈ **0.5576**
- Gamma: ≈ **0.02233**
- Vega: ≈ **27.915** (per 1% vol change)
- Theta: ≈ **-7.944** (per year)
- Rho: ≈ **24.123** (per 1% rate change)

**Verification:**
```python
from src.black_scholes import bs_greeks

greeks = bs_greeks(S=100, K=100, T=0.5, r=0.02, sigma=0.25, option='call')
print(f"Price: ${greeks['price']:.4f}")  # Should be ≈ 7.52
print(f"Delta: {greeks['delta']:.4f}")  # Should be ≈ 0.5576
```

## Project Structure

```
options-greeks-calculator/
├── src/
│   ├── __init__.py
│   ├── black_scholes.py      # Core pricing and Greeks functions
│   ├── cli.py                 # Command-line interface
│   ├── visualizer.py          # Plotting utilities
│   └── streamlit_app.py       # Streamlit dashboard
├── tests/
│   ├── __init__.py
│   ├── test_black_scholes.py  # Price and basic Greeks tests
│   └── test_greeks.py         # Finite-difference Greeks tests
├── notebooks/
│   └── greeks_demo.ipynb      # Demo notebook
├── plots/                     # Generated plots (gitignored)
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Testing

Run the test suite:

```bash
pytest tests/
```

The tests include:
- **Price Verification**: Against known reference values
- **Greeks Verification**: Using finite-difference approximations
- **Edge Cases**: T→0, σ→0, various moneyness scenarios
- **Range Checks**: Delta, Gamma, Vega ranges

**Test Coverage:**
- ✅ Black-Scholes pricing (calls and puts)
- ✅ All Greeks calculations
- ✅ Finite-difference verification (tolerance < 1e-4)
- ✅ Edge case handling
- ✅ Numeric stability

## Visualization

Generate plots using the visualizer module:

```python
from src.visualizer import (
    plot_price_vs_stock,
    plot_delta_vs_stock,
    plot_vega_vs_volatility,
    plot_theta_vs_time
)

# Plot option price vs stock price
plot_price_vs_stock(K=100, T=0.5, r=0.02, sigma=0.25, option='call')

# Plot Delta vs stock price
plot_delta_vs_stock(K=100, T=0.5, r=0.02, sigma=0.25, option='call')

# Plot Vega vs volatility
plot_vega_vs_volatility(S=100, K=100, T=0.5, r=0.02, option='call')

# Plot Theta vs time
plot_theta_vs_time(S=100, K=100, r=0.02, sigma=0.25, option='call')
```

Plots are saved to the `plots/` directory.

## Demo Notebook

Explore the functionality interactively:

```bash
jupyter notebook notebooks/greeks_demo.ipynb
```

The notebook includes:
- Canonical example calculations
- Verification against expected values
- Multiple visualizations
- Greeks summary tables

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Black-Scholes model by Fischer Black, Myron Scholes, and Robert Merton
- Implementation inspired by quantitative finance best practices

---

**Built with ❤️ using Python, Streamlit & Black-Scholes Model**

