"""
Unit tests for Greeks using finite-difference approximations.
"""

import pytest
import numpy as np
from src.black_scholes import bs_price, bs_greeks


class TestGreeksFiniteDifference:
    """Test Greeks using finite-difference approximations."""
    
    # Tolerance for finite-difference tests
    # Slightly relaxed for numerical precision
    TOLERANCE = 1e-3
    
    def test_delta_finite_difference(self):
        """Test Delta using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.01  # Small perturbation
        
        # Finite difference approximation
        price_up = bs_price(S + h, K, T, r, sigma, 'call')
        price_down = bs_price(S - h, K, T, r, sigma, 'call')
        delta_fd = (price_up - price_down) / (2 * h)
        
        # Analytical Delta
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        delta_analytical = greeks['delta']
        
        assert abs(delta_fd - delta_analytical) < self.TOLERANCE
    
    def test_gamma_finite_difference(self):
        """Test Gamma using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.01
        
        # Finite difference approximation
        delta_up = bs_greeks(S + h, K, T, r, sigma, 'call')['delta']
        delta_down = bs_greeks(S - h, K, T, r, sigma, 'call')['delta']
        gamma_fd = (delta_up - delta_down) / (2 * h)
        
        # Analytical Gamma
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        gamma_analytical = greeks['gamma']
        
        assert abs(gamma_fd - gamma_analytical) < self.TOLERANCE
    
    def test_vega_finite_difference(self):
        """Test Vega using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.001  # Small volatility perturbation
        
        # Finite difference approximation
        # Vega is standard formula: change per 0.01 (1 percentage point) change in volatility
        h = 0.01  # 1 percentage point change
        price_up = bs_price(S, K, T, r, sigma + h, 'call')
        price_down = bs_price(S, K, T, r, sigma - h, 'call')
        vega_fd = (price_up - price_down) / (2 * h)  # Standard Vega
        
        # Analytical Vega
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        vega_analytical = greeks['vega']
        
        assert abs(vega_fd - vega_analytical) < self.TOLERANCE
    
    def test_theta_finite_difference(self):
        """Test Theta using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 1e-4  # Small time perturbation (in years)
        
        # Finite difference approximation
        # Theta is negative of price change w.r.t. time
        # As time increases, price typically increases (for ATM), so dP/dT > 0
        # Theta = -dP/dT, so theta < 0
        price_future = bs_price(S, K, T + h, r, sigma, 'call')
        price_current = bs_price(S, K, T, r, sigma, 'call')
        theta_fd = -(price_future - price_current) / h
        
        # Analytical Theta
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        theta_analytical = greeks['theta']
        
        assert abs(theta_fd - theta_analytical) < self.TOLERANCE
    
    def test_rho_finite_difference(self):
        """Test Rho using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.01  # 1 percentage point change
        
        # Finite difference approximation
        # Rho is standard formula: change per 0.01 (1 percentage point) change in rate
        price_up = bs_price(S, K, T, r + h, sigma, 'call')
        price_down = bs_price(S, K, T, r - h, sigma, 'call')
        rho_fd = (price_up - price_down) / (2 * h)  # Standard Rho
        
        # Analytical Rho
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        rho_analytical = greeks['rho']
        
        assert abs(rho_fd - rho_analytical) < self.TOLERANCE
    
    def test_delta_put_finite_difference(self):
        """Test Put Delta using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.01
        
        price_up = bs_price(S + h, K, T, r, sigma, 'put')
        price_down = bs_price(S - h, K, T, r, sigma, 'put')
        delta_fd = (price_up - price_down) / (2 * h)
        
        greeks = bs_greeks(S, K, T, r, sigma, 'put')
        delta_analytical = greeks['delta']
        
        assert abs(delta_fd - delta_analytical) < self.TOLERANCE
    
    def test_gamma_put_finite_difference(self):
        """Test Put Gamma using finite difference."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        h = 0.01
        
        delta_up = bs_greeks(S + h, K, T, r, sigma, 'put')['delta']
        delta_down = bs_greeks(S - h, K, T, r, sigma, 'put')['delta']
        gamma_fd = (delta_up - delta_down) / (2 * h)
        
        greeks = bs_greeks(S, K, T, r, sigma, 'put')
        gamma_analytical = greeks['gamma']
        
        # Gamma should be the same for calls and puts
        assert abs(gamma_fd - gamma_analytical) < self.TOLERANCE
    
    def test_multiple_scenarios(self):
        """Test Greeks across multiple scenarios."""
        scenarios = [
            (100, 100, 0.5, 0.02, 0.25),  # ATM
            (110, 100, 0.5, 0.02, 0.25),  # ITM call
            (90, 100, 0.5, 0.02, 0.25),   # OTM call
            (100, 100, 0.25, 0.02, 0.25), # Shorter time
            (100, 100, 1.0, 0.02, 0.25),  # Longer time
        ]
        
        for S, K, T, r, sigma in scenarios:
            for option in ['call', 'put']:
                # Delta test
                h = 0.01
                price_up = bs_price(S + h, K, T, r, sigma, option)
                price_down = bs_price(S - h, K, T, r, sigma, option)
                delta_fd = (price_up - price_down) / (2 * h)
                
                greeks = bs_greeks(S, K, T, r, sigma, option)
                delta_analytical = greeks['delta']
                
                assert abs(delta_fd - delta_analytical) < self.TOLERANCE, \
                    f"Delta mismatch for {option} at S={S}, K={K}, T={T}"

