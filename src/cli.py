"""
Command-line interface for Options Greeks Calculator.
"""

import click
from tabulate import tabulate
from .black_scholes import bs_price, bs_greeks


@click.command()
@click.option('--S', '--stock-price', 'S', type=float, required=True,
              help='Current stock price')
@click.option('--K', '--strike', 'K', type=float, required=True,
              help='Strike price')
@click.option('--T', '--time', 'T', type=float, required=True,
              help='Time to maturity (in years)')
@click.option('--r', '--rate', 'r', type=float, required=True,
              help='Risk-free interest rate (annualized)')
@click.option('--sigma', '--volatility', 'sigma', type=float, required=True,
              help='Volatility (annualized)')
@click.option('--type', '--option-type', 'option_type', 
              type=click.Choice(['call', 'put'], case_sensitive=False),
              default='call', help='Option type (call or put)')
def main(S, K, T, r, sigma, option_type):
    """
    Calculate Black-Scholes option price and Greeks.
    
    Example:
        python3 -m src.cli --S 100 --K 105 --T 0.5 --r 0.03 --sigma 0.2 --type call
    """
    option_type = option_type.lower()
    
    # Calculate price and Greeks
    greeks = bs_greeks(S, K, T, r, sigma, option_type)
    
    # Prepare output table
    headers = ['Metric', 'Value']
    table_data = [
        ['Option Type', option_type.upper()],
        ['Stock Price (S)', f'{S:.2f}'],
        ['Strike Price (K)', f'{K:.2f}'],
        ['Time to Maturity (T)', f'{T:.4f} years'],
        ['Risk-Free Rate (r)', f'{r:.4f} ({r*100:.2f}%)'],
        ['Volatility (σ)', f'{sigma:.4f} ({sigma*100:.2f}%)'],
        ['', ''],
        ['Option Price', f'{greeks["price"]:.4f}'],
        ['Delta', f'{greeks["delta"]:.6f}'],
        ['Gamma', f'{greeks["gamma"]:.6f}'],
        ['Vega (per 1% vol)', f'{greeks["vega"]:.6f}'],
        ['Theta (per year)', f'{greeks["theta"]:.6f}'],
        ['Theta (per day)', f'{greeks["theta_per_day"]:.6f}'],
        ['Rho (per 1% rate)', f'{greeks["rho"]:.6f}'],
    ]
    
    # Print results
    click.echo('\n' + '='*60)
    click.echo('  OPTIONS GREEKS CALCULATOR')
    click.echo('='*60 + '\n')
    click.echo(tabulate(table_data, headers=headers, tablefmt='grid'))
    click.echo('\n' + '='*60 + '\n')
    
    # Print explanations
    click.echo('Greeks Explanations:')
    click.echo('  • Delta: Sensitivity to stock price movement')
    click.echo('  • Gamma: Sensitivity of Delta to stock price')
    click.echo('  • Vega: Sensitivity to volatility (shown per 1% change)')
    click.echo('  • Theta: Time decay (shown per year and per day)')
    click.echo('  • Rho: Sensitivity to interest rate (shown per 1% change)')
    click.echo()


if __name__ == '__main__':
    main()

