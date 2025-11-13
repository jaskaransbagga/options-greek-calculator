"""
Visualization utilities for options Greeks.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Optional
from .black_scholes import bs_price, bs_greeks


def plot_price_vs_stock(
    K: float,
    T: float,
    r: float,
    sigma: float,
    option: str = 'call',
    S_range: Optional[np.ndarray] = None,
    save_path: Optional[str] = None
) -> None:
    """
    Plot option price vs stock price.
    
    Parameters
    ----------
    K : float
        Strike price
    T : float
        Time to maturity
    r : float
        Risk-free rate
    sigma : float
        Volatility
    option : str, default 'call'
        Option type ('call' or 'put')
    S_range : array-like, optional
        Stock price range. If None, uses K * [0.5, 1.5]
    save_path : str, optional
        Path to save figure. If None, saves to plots/price_vs_stock.png
    """
    if S_range is None:
        S_range = np.linspace(K * 0.5, K * 1.5, 200)
    
    prices = [bs_price(S, K, T, r, sigma, option) for S in S_range]
    
    plt.figure(figsize=(10, 6))
    plt.plot(S_range, prices, linewidth=2, label=f'{option.upper()} Option')
    plt.axvline(x=K, color='r', linestyle='--', alpha=0.5, label=f'Strike (K={K})')
    plt.xlabel('Stock Price (S)', fontsize=12)
    plt.ylabel('Option Price', fontsize=12)
    plt.title(f'Option Price vs Stock Price\n(K={K}, T={T:.2f}, r={r:.2%}, σ={sigma:.2%})', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path is None:
        save_path = 'plots/price_vs_stock.png'
    
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_delta_vs_stock(
    K: float,
    T: float,
    r: float,
    sigma: float,
    option: str = 'call',
    S_range: Optional[np.ndarray] = None,
    save_path: Optional[str] = None
) -> None:
    """
    Plot Delta vs stock price.
    
    Parameters
    ----------
    K : float
        Strike price
    T : float
        Time to maturity
    r : float
        Risk-free rate
    sigma : float
        Volatility
    option : str, default 'call'
        Option type ('call' or 'put')
    S_range : array-like, optional
        Stock price range. If None, uses K * [0.5, 1.5]
    save_path : str, optional
        Path to save figure. If None, saves to plots/delta_vs_stock.png
    """
    if S_range is None:
        S_range = np.linspace(K * 0.5, K * 1.5, 200)
    
    deltas = [bs_greeks(S, K, T, r, sigma, option)['delta'] for S in S_range]
    
    plt.figure(figsize=(10, 6))
    plt.plot(S_range, deltas, linewidth=2, label=f'{option.upper()} Delta')
    plt.axvline(x=K, color='r', linestyle='--', alpha=0.5, label=f'Strike (K={K})')
    plt.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    plt.xlabel('Stock Price (S)', fontsize=12)
    plt.ylabel('Delta', fontsize=12)
    plt.title(f'Delta vs Stock Price\n(K={K}, T={T:.2f}, r={r:.2%}, σ={sigma:.2%})', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path is None:
        save_path = 'plots/delta_vs_stock.png'
    
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_vega_vs_volatility(
    S: float,
    K: float,
    T: float,
    r: float,
    option: str = 'call',
    sigma_range: Optional[np.ndarray] = None,
    save_path: Optional[str] = None
) -> None:
    """
    Plot Vega vs volatility.
    
    Parameters
    ----------
    S : float
        Stock price
    K : float
        Strike price
    T : float
        Time to maturity
    r : float
        Risk-free rate
    option : str, default 'call'
        Option type ('call' or 'put')
    sigma_range : array-like, optional
        Volatility range. If None, uses [0.01, 1.0]
    save_path : str, optional
        Path to save figure. If None, saves to plots/vega_vs_volatility.png
    """
    if sigma_range is None:
        sigma_range = np.linspace(0.01, 1.0, 200)
    
    vegas = [bs_greeks(S, K, T, r, sigma, option)['vega'] for sigma in sigma_range]
    
    plt.figure(figsize=(10, 6))
    plt.plot(sigma_range, vegas, linewidth=2, label=f'{option.upper()} Vega')
    plt.xlabel('Volatility (σ)', fontsize=12)
    plt.ylabel('Vega (per 1% vol change)', fontsize=12)
    plt.title(f'Vega vs Volatility\n(S={S}, K={K}, T={T:.2f}, r={r:.2%})', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path is None:
        save_path = 'plots/vega_vs_volatility.png'
    
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_theta_vs_time(
    S: float,
    K: float,
    r: float,
    sigma: float,
    option: str = 'call',
    T_range: Optional[np.ndarray] = None,
    save_path: Optional[str] = None
) -> None:
    """
    Plot Theta vs time to maturity.
    
    Parameters
    ----------
    S : float
        Stock price
    K : float
        Strike price
    r : float
        Risk-free rate
    sigma : float
        Volatility
    option : str, default 'call'
        Option type ('call' or 'put')
    T_range : array-like, optional
        Time range. If None, uses [0.01, 2.0]
    save_path : str, optional
        Path to save figure. If None, saves to plots/theta_vs_time.png
    """
    if T_range is None:
        T_range = np.linspace(0.01, 2.0, 200)
    
    thetas = [bs_greeks(S, K, T, r, sigma, option)['theta'] for T in T_range]
    
    plt.figure(figsize=(10, 6))
    plt.plot(T_range, thetas, linewidth=2, label=f'{option.upper()} Theta')
    plt.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    plt.xlabel('Time to Maturity (T, years)', fontsize=12)
    plt.ylabel('Theta (per year)', fontsize=12)
    plt.title(f'Theta vs Time to Maturity\n(S={S}, K={K}, r={r:.2%}, σ={sigma:.2%})', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    if save_path is None:
        save_path = 'plots/theta_vs_time.png'
    
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()

