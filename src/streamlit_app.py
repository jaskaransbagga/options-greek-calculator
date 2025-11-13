"""
Streamlit UI for Options Greeks Calculator.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from .black_scholes import bs_price, bs_greeks
from .visualizer import plot_price_vs_stock, plot_delta_vs_stock


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Options Greeks Calculator",
        page_icon="📈",
        layout="wide"
    )
    
    # Title
    st.title("📈 Options Greeks Calculator")
    st.markdown("---")
    
    # Sidebar inputs
    st.sidebar.header("Input Parameters")
    
    S = st.sidebar.slider(
        "Stock Price (S)",
        min_value=50.0,
        max_value=200.0,
        value=100.0,
        step=1.0,
        help="Current stock price"
    )
    
    K = st.sidebar.slider(
        "Strike Price (K)",
        min_value=50.0,
        max_value=200.0,
        value=100.0,
        step=1.0,
        help="Strike price of the option"
    )
    
    T = st.sidebar.slider(
        "Time to Maturity (T, years)",
        min_value=0.01,
        max_value=2.0,
        value=0.5,
        step=0.01,
        help="Time until option expiration in years"
    )
    
    r = st.sidebar.slider(
        "Risk-Free Rate (r)",
        min_value=0.0,
        max_value=0.1,
        value=0.02,
        step=0.001,
        format="%.3f",
        help="Annualized risk-free interest rate"
    )
    
    sigma = st.sidebar.slider(
        "Volatility (σ)",
        min_value=0.01,
        max_value=1.0,
        value=0.25,
        step=0.01,
        format="%.2f",
        help="Annualized volatility"
    )
    
    option_type = st.sidebar.selectbox(
        "Option Type",
        options=['call', 'put'],
        index=0,
        help="Call or Put option"
    )
    
    # Calculate Greeks
    greeks = bs_greeks(S, K, T, r, sigma, option_type)
    
    # Main panel - Results table
    st.header("📊 Option Price & Greeks")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Option Price", f"${greeks['price']:.4f}")
        st.caption("Current option value")
    
    with col2:
        st.metric("Delta", f"{greeks['delta']:.4f}")
        st.caption("Sensitivity to stock price")
    
    with col3:
        st.metric("Gamma", f"{greeks['gamma']:.4f}")
        st.caption("Sensitivity of Delta")
    
    with col4:
        st.metric("Vega", f"{greeks['vega']:.4f}")
        st.caption("Sensitivity to volatility (per 1%)")
    
    col5, col6, col7 = st.columns(3)
    
    with col5:
        st.metric("Theta (per year)", f"{greeks['theta']:.4f}")
        st.caption("Time decay per year")
    
    with col6:
        st.metric("Theta (per day)", f"{greeks['theta_per_day']:.4f}")
        st.caption("Time decay per day")
    
    with col7:
        st.metric("Rho", f"{greeks['rho']:.4f}")
        st.caption("Sensitivity to interest rate (per 1%)")
    
    # Detailed explanations
    with st.expander("📖 Greeks Explanations"):
        st.markdown("""
        **Delta (Δ)**: Measures the sensitivity of the option price to changes in the underlying stock price. 
        - For calls: ranges from 0 to 1 (0 = OTM, 1 = ITM)
        - For puts: ranges from -1 to 0
        
        **Gamma (Γ)**: Measures the rate of change of Delta with respect to the stock price. 
        - Highest for at-the-money options
        - Indicates how much Delta will change for a $1 move in stock price
        
        **Vega (ν)**: Measures sensitivity to volatility changes.
        - Shows how much the option price changes for a 1% increase in volatility
        - Always positive for both calls and puts
        
        **Theta (Θ)**: Measures time decay.
        - Typically negative (options lose value as time passes)
        - Shows how much value is lost per year (or per day)
        
        **Rho (ρ)**: Measures sensitivity to interest rate changes.
        - Positive for calls, negative for puts
        - Shows impact of a 1% increase in risk-free rate
        """)
    
    st.markdown("---")
    
    # Plots
    st.header("📈 Visualizations")
    
    # Create stock price range for plots
    S_range = np.linspace(max(50, K * 0.5), min(200, K * 1.5), 200)
    
    # Plot 1: Price vs Stock Price
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    prices = [bs_price(S_val, K, T, r, sigma, option_type) for S_val in S_range]
    ax1.plot(S_range, prices, linewidth=2, label=f'{option_type.upper()} Option')
    ax1.axvline(x=K, color='r', linestyle='--', alpha=0.5, label=f'Strike (K={K})')
    ax1.axvline(x=S, color='g', linestyle='-', alpha=0.7, linewidth=2, label=f'Current Price (S={S})')
    ax1.set_xlabel('Stock Price (S)', fontsize=12)
    ax1.set_ylabel('Option Price', fontsize=12)
    ax1.set_title(f'Option Price vs Stock Price', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig1)
    
    # Plot 2: Delta vs Stock Price
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    deltas = [bs_greeks(S_val, K, T, r, sigma, option_type)['delta'] for S_val in S_range]
    ax2.plot(S_range, deltas, linewidth=2, label=f'{option_type.upper()} Delta')
    ax2.axvline(x=K, color='r', linestyle='--', alpha=0.5, label=f'Strike (K={K})')
    ax2.axvline(x=S, color='g', linestyle='-', alpha=0.7, linewidth=2, label=f'Current Price (S={S})')
    ax2.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    ax2.set_xlabel('Stock Price (S)', fontsize=12)
    ax2.set_ylabel('Delta', fontsize=12)
    ax2.set_title(f'Delta vs Stock Price', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig2)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 20px;'>"
        "Built with ❤️ using Streamlit & Black-Scholes Model"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == '__main__':
    main()

