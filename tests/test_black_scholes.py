"""
Unit tests for Black-Scholes pricing functions.
"""

import pytest
import numpy as np
from src.black_scholes import d1_d2, bs_price, bs_greeks


class TestD1D2:
    """Test d1_d2 function."""
    
    def test_d1_d2_basic(self):
        """Test basic d1_d2 calculation."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        d1, d2 = d1_d2(S, K, T, r, sigma)
        
        # Expected values (approximate)
        expected_d1 = 0.1500
        expected_d2 = -0.0268
        
        assert abs(d1 - expected_d1) < 0.01
        assert abs(d2 - expected_d2) < 0.01
    
    def test_d1_d2_atm(self):
        """Test at-the-money case."""
        S, K, T, r, sigma = 100, 100, 1.0, 0.05, 0.20
        d1, d2 = d1_d2(S, K, T, r, sigma)
        
        # d1 should be positive (r > 0)
        assert d1 > 0
        assert d2 < d1
    
    def test_d1_d2_zero_time(self):
        """Test edge case: T → 0."""
        S, K, T, r, sigma = 100, 105, 0.0, 0.02, 0.25
        d1, d2 = d1_d2(S, K, T, r, sigma)
        
        # When S < K and T=0, should return negative infinity
        assert d1 < 0 or np.isinf(d1) or d1 == 0
        assert d2 < 0 or np.isinf(d2) or d2 == 0


class TestBSPrice:
    """Test Black-Scholes price function."""
    
    def test_call_price_canonical(self):
        """Test call price with canonical values."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        price = bs_price(S, K, T, r, sigma, 'call')
        
        # Expected price ≈ 7.52
        expected_price = 7.52
        assert abs(price - expected_price) < 0.1
    
    def test_put_price_canonical(self):
        """Test put price with canonical values."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        price = bs_price(S, K, T, r, sigma, 'put')
        
        # Put-call parity: C - P = S - K*exp(-r*T)
        call_price = bs_price(S, K, T, r, sigma, 'call')
        expected_diff = S - K * np.exp(-r * T)
        assert abs(call_price - price - expected_diff) < 1e-4
    
    def test_call_price_itm(self):
        """Test in-the-money call."""
        S, K, T, r, sigma = 110, 100, 0.5, 0.02, 0.25
        price = bs_price(S, K, T, r, sigma, 'call')
        
        # Should be at least intrinsic value
        intrinsic = max(S - K, 0)
        assert price >= intrinsic
    
    def test_put_price_otm(self):
        """Test out-of-the-money put."""
        S, K, T, r, sigma = 90, 100, 0.5, 0.02, 0.25
        price = bs_price(S, K, T, r, sigma, 'put')
        
        # Should be at least intrinsic value
        intrinsic = max(K - S, 0)
        assert price >= intrinsic
    
    def test_price_zero_time(self):
        """Test price at expiration (T=0)."""
        S, K, T, r, sigma = 105, 100, 0.0, 0.02, 0.25
        
        call_price = bs_price(S, K, T, r, sigma, 'call')
        assert abs(call_price - max(S - K, 0)) < 1e-6
        
        put_price = bs_price(S, K, T, r, sigma, 'put')
        assert abs(put_price - max(K - S, 0)) < 1e-6
    
    def test_price_zero_volatility(self):
        """Test price with zero volatility."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.0
        
        call_price = bs_price(S, K, T, r, sigma, 'call')
        expected = max(S - K * np.exp(-r * T), 0)
        assert abs(call_price - expected) < 1e-4
    
    def test_price_non_negative(self):
        """Test that prices are always non-negative."""
        for S in [50, 100, 150]:
            for K in [50, 100, 150]:
                for T in [0.1, 0.5, 1.0]:
                    for sigma in [0.1, 0.3, 0.5]:
                        call_price = bs_price(S, K, T, 0.02, sigma, 'call')
                        put_price = bs_price(S, K, T, 0.02, sigma, 'put')
                        assert call_price >= 0
                        assert put_price >= 0


class TestBSGreeks:
    """Test Black-Scholes Greeks function."""
    
    def test_greeks_canonical(self):
        """Test Greeks with canonical values."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        
        # Expected values (approximate)
        assert abs(greeks['price'] - 7.52) < 0.1
        assert abs(greeks['delta'] - 0.5576) < 0.01
        assert abs(greeks['gamma'] - 0.02233) < 0.001
        # Vega is standard formula (S * N'(d1) * sqrt(T))
        # Expected value ~27.915 for canonical parameters
        assert abs(greeks['vega'] - 27.915) < 0.1
        assert abs(greeks['theta'] - (-7.944)) < 1.0
        # Rho is standard formula
        # Expected value ~24.123 for canonical parameters
        assert abs(greeks['rho'] - 24.123) < 0.5
    
    def test_greeks_structure(self):
        """Test that Greeks dict has all required keys."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        
        required_keys = ['price', 'delta', 'gamma', 'vega', 'theta', 'theta_per_day', 'rho']
        for key in required_keys:
            assert key in greeks
            assert isinstance(greeks[key], (int, float))
    
    def test_delta_range_call(self):
        """Test that call delta is in [0, 1]."""
        for S in [50, 100, 150]:
            for K in [50, 100, 150]:
                greeks = bs_greeks(S, K, 0.5, 0.02, 0.25, 'call')
                assert 0 <= greeks['delta'] <= 1
    
    def test_delta_range_put(self):
        """Test that put delta is in [-1, 0]."""
        for S in [50, 100, 150]:
            for K in [50, 100, 150]:
                greeks = bs_greeks(S, K, 0.5, 0.02, 0.25, 'put')
                assert -1 <= greeks['delta'] <= 0
    
    def test_gamma_positive(self):
        """Test that gamma is always positive."""
        for S in [50, 100, 150]:
            for K in [50, 100, 150]:
                for option in ['call', 'put']:
                    greeks = bs_greeks(S, K, 0.5, 0.02, 0.25, option)
                    assert greeks['gamma'] >= 0
    
    def test_vega_positive(self):
        """Test that vega is always positive."""
        for S in [50, 100, 150]:
            for K in [50, 100, 150]:
                for option in ['call', 'put']:
                    greeks = bs_greeks(S, K, 0.5, 0.02, 0.25, option)
                    assert greeks['vega'] >= 0
    
    def test_theta_per_day(self):
        """Test that theta_per_day = theta / 365."""
        S, K, T, r, sigma = 100, 100, 0.5, 0.02, 0.25
        greeks = bs_greeks(S, K, T, r, sigma, 'call')
        
        expected_theta_per_day = greeks['theta'] / 365.0
        assert abs(greeks['theta_per_day'] - expected_theta_per_day) < 1e-6

