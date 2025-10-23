# MicroBurbs - Australian Residential Property Investment Dashboard

**A data-driven tool for Australian property investors to identify high-quality investment opportunities**

## What is ARPIS?

**Australian Residential Property Investor Score (ARPIS)** is a comprehensive metric (0-100) that evaluates suburbs based on three critical factors:

### The Formula

```
ARPIS = (Growth Momentum × 40%) + (Yield Quality × 35%) + (Risk Buffer × 25%)
```

### Component Breakdown

#### 1. Growth Momentum (40% weight)
**Answers:** "Will property prices keep rising?"

**Calculates:**
- 3-year price CAGR (compound annual growth rate)
- Recent momentum (6-month acceleration vs long-term trend)
- Market liquidity (days on market vs historical average)

**Formula:**
```python
growth_momentum = (
    (price_growth_3yr * 2) * 0.5 +      # Long-term appreciation
    (momentum_factor - 1) * 0.3 +        # Acceleration bonus
    liquidity_score * 0.2                # Market strength
)
```

**Interpretation:**
- **0.80-1.00:** Hot market (8-12% annual growth, strong buyer competition)
- **0.50-0.79:** Steady growth (4-7% annually)
- **0.20-0.49:** Flat market (sub-3% growth)
- **0.00-0.19:** Declining market

---

#### 2. Yield Quality (35% weight)
**Answers:** "Will rental income cover my mortgage?"

**Calculates:**
- Current gross rental yield
- 3-year rental growth trajectory
- Vacancy risk (local vacancy rate)
- Yield stability (rental growth vs price growth ratio)

**Formula:**
```python
yield_quality = (
    (current_yield / 6.0) * 0.4 +        # Gross yield (6% = excellent)
    (rental_growth_3yr * 10) * 0.3 +     # Rent appreciation
    vacancy_penalty * 0.2 +              # Market tightness
    min(yield_stability, 1.0) * 0.1      # Balance indicator
)
```

**Interpretation:**
- **0.80-1.00:** Excellent cashflow (4.5%+ yield, rents outpacing prices)
- **0.50-0.79:** Serviceable (3.5-4.5% yield, stable)
- **0.20-0.49:** Marginal (sub-3.5% yield)
- **0.00-0.19:** Negative cashflow risk

---

#### 3. Risk Buffer (25% weight)
**Answers:** "How safe is this investment during downturns?"

**Calculates:**
- Price volatility (standard deviation of quarterly returns)
- Recession resilience (2020 COVID drawdown test)
- Economic diversity (employment mix, industry spread)

**Formula:**
```python
risk_buffer = (
    stability_score * 0.40 +       # Low volatility = higher score
    resilience_score * 0.35 +      # COVID survival test
    employment_diversity * 0.25    # Economic base strength
)
```

**Interpretation:**
- **0.80-1.00:** Bulletproof (<5% COVID drawdown, diverse economy)
- **0.50-0.79:** Stable (blue-chip suburbs)
- **0.20-0.49:** Volatile (10-15% price swings)
- **0.00-0.19:** High risk (boom/bust cycles)

---

## Why ARPIS is Better Than Other Metrics

| Traditional Metric | Limitation | ARPIS Advantage |
|-------------------|------------|-----------------|
| **Gross Yield Only** | Ignores capital growth potential | Combines yield + growth + safety |
| **3-Year Capital Growth** | Doesn't account for cashflow or risk | Includes yield quality and downside protection |
| **Median Price** | No context on value or momentum | Shows if price is justified by fundamentals |
| **Vacancy Rate Snapshot** | Just one point in time | Tracks vacancy trends + rental growth |
| **Suburb Ranking Lists** | Subjective, no methodology | Transparent, replicable formula |

**ARPIS provides:**
- **One number to compare** any suburb in Australia
- **Forward-looking signals** (momentum indicators catch trends early)
- **Risk-adjusted returns** (not just chasing growth or yield alone)
- **Actionable thresholds** (70+ = strong buy, <50 = avoid)

---

## ARPIS Score Interpretation Guide

| Score Range | Rating | Investment Action | Characteristics |
|------------|--------|------------------|-----------------|
| **85-100** | Exceptional | Strong Buy | Rare combo of growth + yield + safety |
| **70-84** | Strong | Buy | Top quartile opportunity |
| **50-69** | Moderate | Consider | Due diligence required |
| **30-49** | Weak | Wait | Fundamentals improving but not there yet |
| **0-29** | Poor | Avoid | High risk, weak fundamentals |

---

## Example: Real-World ARPIS Calculation

### Suburb: Brisbane Inner West (Paddington/Toowong area)

**Historical Data (2021-2024):**
- Median price 3 years ago: $850,000 → Now: $1,050,000
- Rental yield: 4.2% (weekly rent $850, property value $1.05M)
- 3-year rental growth: $720/wk → $850/wk (18% increase, 5.7% CAGR)
- Days on market: 25 days (vs 35 historical avg)
- COVID drawdown: -3% (peak Mar 2020 to trough Sep 2020)
- Vacancy rate: 1.8% (tight market)
- Economic base: Diverse (healthcare, education, government, tech)

**ARPIS Calculation:**

**1. Growth Momentum:**
```
3yr CAGR = ((1,050,000 / 850,000)^(1/3)) - 1 = 7.3%
Recent 6mo = 4.5% annualized
Momentum factor = (4.5% / (7.3%/2)) = 1.23 (accelerating)
Liquidity score = 1 - (25 / 35) = 0.29

Growth Momentum = (0.073*2)*0.5 + (1.23-1)*0.3 + 0.29*0.2
                = 0.073 + 0.069 + 0.058
                = 0.82
```

**2. Yield Quality:**
```
Current yield = 4.2%
Rental growth 3yr = 5.7% CAGR
Vacancy penalty = 1 - (1.8/5.0) = 0.64
Yield stability = 5.7% / 7.3% = 0.78

Yield Quality = (4.2/6.0)*0.4 + (0.057*10)*0.3 + 0.64*0.2 + 0.78*0.1
              = 0.28 + 0.17 + 0.13 + 0.08
              = 0.66
```

**3. Risk Buffer:**
```
Price volatility = 8% std dev → Stability = 1 - (0.08/0.15) = 0.47
COVID drawdown = -3% → Resilience = 1 + (-0.03/0.20) = 0.85
Employment diversity = 0.75 (strong mix)

Risk Buffer = 0.47*0.40 + 0.85*0.35 + 0.75*0.25
            = 0.19 + 0.30 + 0.19
            = 0.68
```

**Final ARPIS:**
```
ARPIS = 0.82*40 + 0.66*35 + 0.68*25
      = 32.8 + 23.1 + 17.0
      = 72.9 / 100
```

**Verdict:** **Strong Buy (73/100)**
- Excellent growth momentum (8.2/10)
- Good yield quality (6.6/10)
- Solid risk buffer (6.8/10)
- **Action:** This is a top-quartile opportunity combining capital growth + cashflow

---

## Installation & Usage

### Quick Start

**1. Install Dependencies**
```bash
pip3 install flask pandas numpy
```

**2. Navigate to Project Directory**
```bash
cd microburbs
```

**3. Start the Dashboard**
```bash
# Option 1: Using the quick start script
./run.sh

# Option 2: Direct Python execution
python3 app.py
```

**4. Open in Browser**
```
http://localhost:8088
```

The dashboard will automatically load with default search criteria showing matching suburbs.

---

### Running Tests

**Execute the comprehensive test suite (26 tests):**
```bash
python3 test_app.py
```

**Expected Output:**
```
================================================================================
MicroBurbs Test Suite
Copyright (c) 2025 Matthieu Stone
================================================================================

test_arpis_components_exist ... ok
test_arpis_formula_weightings ... ok
test_arpis_score_range ... ok
...
----------------------------------------------------------------------
Ran 26 tests in 0.028s

OK
================================================================================
Tests run: 26
Successes: 26
Failures: 0
Errors: 0
================================================================================
```

**Test Coverage:**
- ✅ ARPIS calculation logic (7 tests)
- ✅ Financial projections (5 tests)
- ✅ API endpoints (10 tests)
- ✅ Data integrity (4 tests)

---

### Features

1. **Investor Profile Input**
   - Available capital
   - Risk tolerance (Conservative / Balanced / Aggressive)
   - Investment horizon (years)
   - Minimum yield requirement
   - Minimum ARPIS score threshold

2. **Suburb Matching & Sorting**
   - Filters suburbs based on your criteria
   - Ranks by ARPIS score (default)
   - **Click any column heading to sort** (ascending/descending)
   - Shows detailed breakdown of each component

3. **Financial Projections**
   - 10-year property value forecast
   - Rental income projections
   - Break-even analysis (includes stamp duty, agent fees)
   - Total return calculator (capital gain + rental yield)

4. **Comparison Tools**
   - ARPIS vs traditional metrics
   - Yield trap detection (high yield, low growth)
   - Risky growth warnings (high growth, high volatility)
   - Side-by-side suburb comparison

---

## Data Sources

This prototype uses **mock data** based on realistic Australian market conditions (2020-2024).

For production use, integrate:
- **CoreLogic RP Data:** Property prices, sales volumes, rental data
- **Domain/REA:** Listing data, days on market
- **ABS (Australian Bureau of Statistics):** Employment, demographics, building approvals
- **SQM Research:** Vacancy rates, rental yields

---

## Limitations & Disclaimers

1. **Historical performance ≠ future results** - ARPIS uses past trends to predict future outcomes, but markets change
2. **Macro factors not included** - Interest rate changes, immigration policy, tax law changes affect all suburbs
3. **Property-specific risks** - ARPIS evaluates suburbs, not individual properties (building quality, land size, etc.)
4. **Due diligence required** - Always inspect properties, review contracts, consult professionals

**ARPIS is a screening tool, not investment advice.**

---

## Technical Architecture

```
microburbs/
├── app.py                 # Flask backend + ARPIS calculation engine
├── test_app.py            # Comprehensive test suite (26 tests)
├── run.sh                 # Quick start script
├── LICENSE                # MIT License
├── README.md              # This file
├── QUICKSTART.md          # Quick reference guide
├── data/
│   └── suburbs.json       # Mock suburb dataset (88 suburbs)
├── static/
│   ├── css/
│   │   └── style.css      # Dashboard styling + sortable tables
│   └── js/
│       └── dashboard.js   # Vanilla JS frontend + Chart.js integration
└── templates/
    └── index.html         # Main dashboard page
```

**Technology Stack:**
- **Backend:** Flask (Python) - RESTful API + calculation engine
- **Frontend:** Vanilla JavaScript - No frameworks, pure DOM manipulation
- **Charts:** Chart.js (CDN) - Property value & rental projections
- **Data:** JSON mock data (88 suburbs: $400k-$7.5M) - Easily replaceable with real API calls
- **Testing:** Python unittest - 26 tests covering all core functionality

---

## Contributing

To add real data sources:
1. Replace `data/suburbs.json` with API calls to CoreLogic/Domain
2. Update `calculate_arpis()` in `app.py` to use live data
3. Add caching layer (Redis) for API rate limiting
4. Implement quarterly data refresh pipeline

---

## License

MIT License

Copyright (c) 2025 Matthieu Stone. All rights reserved.

See [LICENSE](LICENSE) file for full details.

---

## API Reference

### GET /api/suburbs
Get all suburbs with ARPIS scores and optional filtering.

**Query Parameters:**
- `max_price` (int) - Maximum property price
- `min_yield` (float) - Minimum rental yield %
- `min_arpis` (float) - Minimum ARPIS score
- `risk_tolerance` (string) - "conservative", "balanced", or "aggressive"

**Example:**
```bash
curl "http://localhost:8088/api/suburbs?max_price=1500000&min_yield=3.5&min_arpis=60"
```

### GET /api/suburb/:id
Get detailed information for a specific suburb.

**Example:**
```bash
curl "http://localhost:8088/api/suburb/1"
```

### POST /api/suburb/:id/projections
Calculate 10-year financial projections.

**Request Body:**
```json
{
  "investment_amount": 200000,
  "loan_amount": 800000,
  "interest_rate": 0.065,
  "years": 10
}
```

**Example:**
```bash
curl -X POST "http://localhost:8088/api/suburb/1/projections" \
  -H "Content-Type: application/json" \
  -d '{"investment_amount": 200000, "loan_amount": 800000, "interest_rate": 0.065, "years": 10}'
```

### GET /api/compare
Compare ARPIS vs traditional metrics for all suburbs.

**Example:**
```bash
curl "http://localhost:8088/api/compare"
```

---

**Built for Australian residential property investors who value data-driven decision-making over speculation.**
