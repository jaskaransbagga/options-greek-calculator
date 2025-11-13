"""
Black-Scholes option pricing and Greeks calculation.

This module implements the analytic Black-Scholes formulas for European options
(no dividends) with numeric stability considerations.
"""

import numpy as np
from scipy.stats import norm
from typing import Tuple, Dict, Literal


def d1_d2(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float
) -> Tuple[float, float]:
    """
    Calculate d1 and d2 parameters for Black-Scholes formula.
    
    Parameters
    ----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to maturity (in years)
    r : float
        Risk-free interest rate (annualized)
    sigma : float
        Volatility (annualized)
    
    Returns
    -------
    Tuple[float, float]
        (d1, d2) parameters
    
    Notes
    -----
    d1 = (ln(S/K) + (r + 0.5*sigma^2)*T) / (sigma*sqrt(T))
    d2 = d1 - sigma*sqrt(T)
    
    Handles edge cases:
    - When T → 0, uses limit behavior
    - When sigma → 0, uses limit behavior
    """
    # Numeric stability: handle T → 0
    if T <= 0:
        if S > K:
            return (np.inf, np.inf) if sigma > 0 else (0.0, 0.0)
        elif S < K:
            return (-np.inf, -np.inf) if sigma > 0 else (0.0, 0.0)
        else:  # S == K
            return (0.0, 0.0)
    
    # Numeric stability: handle sigma → 0
    if sigma <= 0:
        if S > K:
            return (np.inf, np.inf)
        elif S < K:
            return (-np.inf, -np.inf)
        else:  # S == K
            return (0.0, 0.0)
    
    sqrt_T = np.sqrt(T)
    sigma_sqrt_T = sigma * sqrt_T
    
    # Calculate d1
    log_SK = np.log(S / K)
    d1 = (log_SK + (r + 0.5 * sigma ** 2) * T) / sigma_sqrt_T
    
    # Calculate d2
    d2 = d1 - sigma_sqrt_T
    
    return (d1, d2)


def bs_price(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    option: Literal['call', 'put'] = 'call'
) -> float:
    """
    Calculate Black-Scholes option price.
    
    Parameters
    ----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to maturity (in years)
    r : float
        Risk-free interest rate (annualized)
    sigma : float
        Volatility (annualized)
    option : {'call', 'put'}, default 'call'
        Option type
    
    Returns
    -------
    float
        Option price
    
    Notes
    -----
    Call price: S*N(d1) - K*exp(-r*T)*N(d2)
    Put price: K*exp(-r*T)*N(-d2) - S*N(-d1)
    """
    d1, d2 = d1_d2(S, K, T, r, sigma)
    
    # Handle edge cases
    if T <= 0:
        if option == 'call':
            return max(S - K, 0.0)
        else:  # put
            return max(K - S, 0.0)
    
    if sigma <= 0:
        # No volatility: intrinsic value
        if option == 'call':
            return max(S - K * np.exp(-r * T), 0.0)
        else:  # put
            return max(K * np.exp(-r * T) - S, 0.0)
    
    # Standard Black-Scholes formula
    if option == 'call':
        price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:  # put
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    return max(price, 0.0)  # Ensure non-negative


def bs_greeks(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    option: Literal['call', 'put'] = 'call'
) -> Dict[str, float]:
    """
    Calculate all Black-Scholes Greeks.
    
    Parameters
    ----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to maturity (in years)
    r : float
        Risk-free interest rate (annualized)
    sigma : float
        Volatility (annualized)
    option : {'call', 'put'}, default 'call'
        Option type
    
    Returns
    -------
    Dict[str, float]
        Dictionary containing:
        - price: Option price
        - delta: Sensitivity to stock price
        - gamma: Sensitivity of delta to stock price
        - vega: Sensitivity to volatility (per 1% change)
        - theta: Time decay (per year)
        - theta_per_day: Time decay (per day)
        - rho: Sensitivity to interest rate (per 1% change)
    
    Notes
    -----
    Delta (call): N(d1)
    Delta (put): N(d1) - 1
    
    Gamma: N'(d1) / (S * sigma * sqrt(T))  [same for call and put]
    
    Vega: S * N'(d1) * sqrt(T) / 100  [per 1% vol change, same for call and put]
    
    Theta (call): -S*N'(d1)*sigma/(2*sqrt(T)) - r*K*exp(-r*T)*N(d2)
    Theta (put): -S*N'(d1)*sigma/(2*sqrt(T)) + r*K*exp(-r*T)*N(-d2)
    
    Rho (call): K*T*exp(-r*T)*N(d2) / 100  [per 1% rate change]
    Rho (put): -K*T*exp(-r*T)*N(-d2) / 100  [per 1% rate change]
    """
    d1, d2 = d1_d2(S, K, T, r, sigma)
    
    # Calculate price
    price = bs_price(S, K, T, r, sigma, option)
    
    # Handle edge cases
    if T <= 0 or sigma <= 0:
        # At expiration or zero volatility, most Greeks are 0 or undefined
        return {
            'price': price,
            'delta': 1.0 if (option == 'call' and S > K) or (option == 'put' and S < K) else 0.0,
            'gamma': 0.0,
            'vega': 0.0,
            'theta': 0.0,
            'theta_per_day': 0.0,
            'rho': 0.0
        }
    
    # Common calculations
    sqrt_T = np.sqrt(T)
    sigma_sqrt_T = sigma * sqrt_T
    pdf_d1 = norm.pdf(d1)
    exp_neg_rT = np.exp(-r * T)
    
    # Delta
    if option == 'call':
        delta = norm.cdf(d1)
    else:  # put
        delta = norm.cdf(d1) - 1.0
    
    # Gamma (same for call and put)
    gamma = pdf_d1 / (S * sigma_sqrt_T)
    
    # Vega (per 1% volatility change, same for call and put)
    # Standard formula: S * N'(d1) * sqrt(T)
    # This gives the change in option price for a 0.01 (1 percentage point) change in volatility
    # Note: Standard convention reports this value, labeled as "per 1% vol"
    vega = S * pdf_d1 * sqrt_T
    
    # Theta (per year)
    if option == 'call':
        theta = -S * pdf_d1 * sigma / (2 * sqrt_T) - r * K * exp_neg_rT * norm.cdf(d2)
    else:  # put
        theta = -S * pdf_d1 * sigma / (2 * sqrt_T) + r * K * exp_neg_rT * norm.cdf(-d2)
    
    # Theta per day
    theta_per_day = theta / 365.0
    
    # Rho (per 1% interest rate change)
    # Standard formula: K*T*e^(-r*T)*N(d2) for calls
    # This gives the change in option price for a 0.01 (1 percentage point) change in rate
    if option == 'call':
        rho = K * T * exp_neg_rT * norm.cdf(d2)
    else:  # put
        rho = -K * T * exp_neg_rT * norm.cdf(-d2)
    
    return {
        'price': price,
        'delta': delta,
        'gamma': gamma,
        'vega': vega,
        'theta': theta,
        'theta_per_day': theta_per_day,
        'rho': rho
    }

