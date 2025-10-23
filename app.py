#!/usr/bin/env python3
"""
MicroBurbs - Australian Residential Property Investment Dashboard
Flask backend with ARPIS calculation engine
"""

from flask import Flask, render_template, jsonify, request
import json
import math
from pathlib import Path

app = Flask(__name__)

# Load suburb data
DATA_PATH = Path(__file__).parent / 'data' / 'suburbs.json'

def load_suburbs():
    """Load suburb data from JSON file"""
    with open(DATA_PATH, 'r') as f:
        return json.load(f)


def calculate_arpis(suburb):
    """
    Calculate Australian Residential Property Investor Score (ARPIS)

    Formula: ARPIS = (Growth Momentum × 0.40) + (Yield Quality × 0.35) + (Risk Buffer × 0.25)

    Returns: dict with ARPIS score and component breakdowns
    """

    # =========================================================================
    # COMPONENT 1: GROWTH MOMENTUM (40% weight)
    # =========================================================================

    # 1.1 Calculate 3-year price CAGR
    years = 3
    price_growth_3yr = ((suburb['median_price'] / suburb['price_3yr_ago']) ** (1/years)) - 1

    # 1.2 Calculate recent momentum (6-month annualized growth)
    recent_6mo_growth = (suburb['median_price'] / suburb['price_6mo_ago']) - 1
    recent_6mo_annualized = ((1 + recent_6mo_growth) ** 2) - 1

    # 1.3 Momentum factor (is growth accelerating?)
    avg_6mo_trend = price_growth_3yr / 2  # Expected 6-month growth based on trend
    momentum_factor = recent_6mo_annualized / (avg_6mo_trend + 0.001)  # Avoid div by zero

    # 1.4 Market liquidity (lower DOM = stronger market)
    liquidity_score = max(0, 1 - (suburb['days_on_market'] / suburb['historical_avg_dom']))

    # Combined Growth Momentum (0-1 scale) - RECALIBRATED for better scores
    # 8% growth should score ~0.65, 10% growth should score ~0.8
    growth_momentum = min(1.0, max(0.0,
        (min(price_growth_3yr * 6, 1.0)) * 0.6 +       # CAGR contribution (10% = 0.6)
        (min(max(momentum_factor - 1, 0), 0.5)) * 0.25 + # Acceleration bonus
        liquidity_score * 0.15                           # Market strength
    ))

    # =========================================================================
    # COMPONENT 2: YIELD QUALITY (35% weight)
    # =========================================================================

    # 2.1 Current gross rental yield
    annual_rent = suburb['weekly_rent'] * 52
    current_yield = (annual_rent / suburb['median_price']) * 100

    # 2.2 Rental growth trajectory (3-year CAGR)
    rental_growth_3yr = ((suburb['weekly_rent'] / suburb['rent_3yr_ago']) ** (1/years)) - 1

    # 2.3 Vacancy penalty (5% vacancy = high risk)
    vacancy_penalty = max(0, 1 - (suburb['vacancy_rate'] / 5.0))

    # 2.4 Yield stability (are rents keeping pace with prices?)
    yield_stability = min(1.0, rental_growth_3yr / (price_growth_3yr + 0.001))

    # Combined Yield Quality (0-1 scale)
    yield_quality = min(1.0, max(0.0,
        (current_yield / 6.0) * 0.4 +                  # Yield score (6% = excellent)
        (rental_growth_3yr * 10) * 0.3 +               # Rent appreciation
        vacancy_penalty * 0.2 +                         # Market tightness
        yield_stability * 0.1                           # Rent/price balance
    ))

    # =========================================================================
    # COMPONENT 3: RISK BUFFER (25% weight)
    # =========================================================================

    # 3.1 Price stability (lower volatility = better)
    stability_score = max(0, 1 - min(suburb['price_volatility'] / 0.15, 1.0))

    # 3.2 Recession resilience (COVID-19 drawdown test)
    covid_drawdown = (suburb['covid_low_price'] / suburb['covid_peak_price']) - 1
    resilience_score = max(0, min(1.0, 1 + (covid_drawdown / 0.20)))  # -20% = max penalty

    # 3.3 Economic diversity
    employment_diversity = suburb['employment_diversity']

    # Combined Risk Buffer (0-1 scale)
    risk_buffer = min(1.0, max(0.0,
        stability_score * 0.40 +
        resilience_score * 0.35 +
        employment_diversity * 0.25
    ))

    # =========================================================================
    # FINAL ARPIS CALCULATION
    # =========================================================================

    arpis = (growth_momentum * 40) + (yield_quality * 35) + (risk_buffer * 25)

    # Detailed breakdown
    return {
        'arpis': round(arpis, 1),
        'growth_momentum': round(growth_momentum, 3),
        'yield_quality': round(yield_quality, 3),
        'risk_buffer': round(risk_buffer, 3),
        'details': {
            'price_growth_3yr': round(price_growth_3yr * 100, 1),
            'momentum_factor': round(momentum_factor, 2),
            'current_yield': round(current_yield, 2),
            'rental_growth_3yr': round(rental_growth_3yr * 100, 1),
            'covid_drawdown': round(covid_drawdown * 100, 1),
            'stability_score': round(stability_score, 2),
            'resilience_score': round(resilience_score, 2)
        }
    }


def calculate_traditional_metrics(suburb):
    """Calculate traditional metrics for comparison"""
    annual_rent = suburb['weekly_rent'] * 52
    gross_yield = (annual_rent / suburb['median_price']) * 100
    price_growth_3yr = ((suburb['median_price'] / suburb['price_3yr_ago']) ** (1/3)) - 1

    return {
        'gross_yield': round(gross_yield, 2),
        'price_growth_3yr': round(price_growth_3yr * 100, 1),
        'median_price': suburb['median_price'],
        'vacancy_rate': suburb['vacancy_rate'],
        'days_on_market': suburb['days_on_market']
    }


def calculate_financial_projections(suburb, investment_amount, loan_amount, interest_rate, years=10):
    """
    Calculate 10-year property value, rental income, and break-even projections
    """
    # Get ARPIS components for growth projections
    arpis_data = calculate_arpis(suburb)

    # Estimated annual growth rates based on historical data
    price_growth_annual = ((suburb['median_price'] / suburb['price_3yr_ago']) ** (1/3)) - 1
    rental_growth_annual = ((suburb['weekly_rent'] / suburb['rent_3yr_ago']) ** (1/3)) - 1

    # Initial values
    initial_price = suburb['median_price']
    initial_weekly_rent = suburb['weekly_rent']
    deposit = investment_amount
    loan_principal = loan_amount

    # Calculate stamp duty and fees
    stamp_duty = initial_price * suburb['stamp_duty_rate']
    agent_fees = initial_price * suburb['agent_fee_rate']
    total_upfront_costs = stamp_duty + agent_fees

    projections = []

    for year in range(years + 1):
        # Property value projection
        property_value = initial_price * ((1 + price_growth_annual) ** year)

        # Rental income projection
        weekly_rent = initial_weekly_rent * ((1 + rental_growth_annual) ** year)
        annual_rent_income = weekly_rent * 52

        # Loan calculations
        annual_interest = loan_principal * interest_rate

        # Net cashflow (simplified - rent minus interest)
        net_cashflow = annual_rent_income - annual_interest

        # Equity (property value minus loan)
        equity = property_value - loan_principal

        # Capital gain from initial price
        capital_gain = property_value - initial_price

        # Total return = capital gain + cumulative net cashflow
        cumulative_cashflow = net_cashflow * year if year > 0 else 0
        total_return = capital_gain + cumulative_cashflow - total_upfront_costs

        # ROI on initial investment
        roi = (total_return / (deposit + total_upfront_costs)) * 100 if year > 0 else 0

        projections.append({
            'year': year,
            'property_value': round(property_value, 0),
            'weekly_rent': round(weekly_rent, 0),
            'annual_rent_income': round(annual_rent_income, 0),
            'annual_interest': round(annual_interest, 0),
            'net_cashflow': round(net_cashflow, 0),
            'equity': round(equity, 0),
            'capital_gain': round(capital_gain, 0),
            'total_return': round(total_return, 0),
            'roi': round(roi, 1)
        })

    # Calculate break-even point (when total return becomes positive)
    break_even_year = None
    for proj in projections:
        if proj['total_return'] > 0 and break_even_year is None:
            break_even_year = proj['year']
            break

    return {
        'projections': projections,
        'break_even_year': break_even_year,
        'upfront_costs': {
            'stamp_duty': round(stamp_duty, 0),
            'agent_fees': round(agent_fees, 0),
            'total': round(total_upfront_costs, 0)
        }
    }


@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('index.html')


@app.route('/api/suburbs', methods=['GET'])
def get_suburbs():
    """
    Get all suburbs with ARPIS scores
    Optional query params for filtering:
    - min_arpis: minimum ARPIS score
    - max_price: maximum property price
    - min_yield: minimum rental yield %
    - risk_tolerance: conservative/balanced/aggressive
    """
    suburbs = load_suburbs()

    # Calculate ARPIS for each suburb
    results = []
    for suburb in suburbs:
        arpis_data = calculate_arpis(suburb)
        traditional = calculate_traditional_metrics(suburb)

        result = {
            **suburb,
            **arpis_data,
            'traditional_metrics': traditional
        }
        results.append(result)

    # Apply filters
    min_arpis = request.args.get('min_arpis', type=float)
    max_price = request.args.get('max_price', type=int)
    min_yield = request.args.get('min_yield', type=float)
    risk_tolerance = request.args.get('risk_tolerance', type=str)
    state = request.args.get('state', type=str)
    city = request.args.get('city', type=str)

    filtered = results

    if min_arpis:
        filtered = [s for s in filtered if s['arpis'] >= min_arpis]

    if max_price:
        filtered = [s for s in filtered if s['median_price'] <= max_price]

    if min_yield:
        filtered = [s for s in filtered if s['traditional_metrics']['gross_yield'] >= min_yield]

    if risk_tolerance:
        if risk_tolerance == 'conservative':
            # High risk buffer required
            filtered = [s for s in filtered if s['risk_buffer'] >= 0.6]
        elif risk_tolerance == 'balanced':
            filtered = [s for s in filtered if s['risk_buffer'] >= 0.4]
        # Aggressive = no additional filter

    if state:
        filtered = [s for s in filtered if s['state'] == state]

    if city:
        filtered = [s for s in filtered if s['city'].lower() == city.lower()]

    # Sort by ARPIS descending
    filtered.sort(key=lambda x: x['arpis'], reverse=True)

    return jsonify(filtered)


@app.route('/api/suburb/<int:suburb_id>', methods=['GET'])
def get_suburb_detail(suburb_id):
    """Get detailed information for a specific suburb"""
    suburbs = load_suburbs()
    suburb = next((s for s in suburbs if s['id'] == suburb_id), None)

    if not suburb:
        return jsonify({'error': 'Suburb not found'}), 404

    arpis_data = calculate_arpis(suburb)
    traditional = calculate_traditional_metrics(suburb)

    return jsonify({
        **suburb,
        **arpis_data,
        'traditional_metrics': traditional
    })


@app.route('/api/suburb/<int:suburb_id>/projections', methods=['POST'])
def get_suburb_projections(suburb_id):
    """
    Calculate financial projections for a suburb

    POST body:
    {
        "investment_amount": 200000,
        "loan_amount": 800000,
        "interest_rate": 0.065,
        "years": 10
    }
    """
    suburbs = load_suburbs()
    suburb = next((s for s in suburbs if s['id'] == suburb_id), None)

    if not suburb:
        return jsonify({'error': 'Suburb not found'}), 404

    data = request.get_json()
    investment_amount = data.get('investment_amount', 200000)
    loan_amount = data.get('loan_amount', 800000)
    interest_rate = data.get('interest_rate', 0.065)
    years = data.get('years', 10)

    projections = calculate_financial_projections(
        suburb, investment_amount, loan_amount, interest_rate, years
    )

    return jsonify(projections)


@app.route('/api/compare', methods=['GET'])
def compare_metrics():
    """
    Compare ARPIS vs traditional metrics for all suburbs
    Returns data showing why ARPIS is better
    """
    suburbs = load_suburbs()

    comparisons = []
    for suburb in suburbs:
        arpis_data = calculate_arpis(suburb)
        traditional = calculate_traditional_metrics(suburb)

        # Show cases where traditional metrics mislead
        high_yield_low_growth = (
            traditional['gross_yield'] > 5.0 and
            traditional['price_growth_3yr'] < 3.0
        )

        high_growth_high_risk = (
            traditional['price_growth_3yr'] > 7.0 and
            arpis_data['risk_buffer'] < 0.4
        )

        comparisons.append({
            'id': suburb['id'],
            'name': suburb['name'],
            'city': suburb['city'],
            'arpis': arpis_data['arpis'],
            'traditional_metrics': traditional,
            'arpis_components': {
                'growth_momentum': arpis_data['growth_momentum'],
                'yield_quality': arpis_data['yield_quality'],
                'risk_buffer': arpis_data['risk_buffer']
            },
            'warnings': {
                'yield_trap': high_yield_low_growth,
                'risky_growth': high_growth_high_risk
            }
        })

    return jsonify(comparisons)


if __name__ == '__main__':
    print("=" * 80)
    print("MicroBurbs Dashboard Starting...")
    print("=" * 80)
    print("\n🏘️  Australian Residential Property Investment Dashboard")
    print(f"\n📊 Loaded {len(load_suburbs())} suburbs")
    print("\n🌐 Access the dashboard at: http://localhost:8088")
    print("\n⚡ API Endpoints:")
    print("   GET  /api/suburbs - List all suburbs with ARPIS scores")
    print("   GET  /api/suburb/<id> - Detailed suburb information")
    print("   POST /api/suburb/<id>/projections - Financial projections")
    print("   GET  /api/compare - ARPIS vs traditional metrics")
    print("\n" + "=" * 80)

    app.run(host='0.0.0.0', port=8088, debug=True)
