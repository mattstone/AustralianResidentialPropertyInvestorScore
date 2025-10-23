# MicroBurbs - Quick Start Guide

## 🚀 Getting Started

### Installation

1. **Install Dependencies**
   ```bash
   pip3 install flask pandas numpy
   ```

2. **Start the Dashboard**
   ```bash
   cd microburbs
   ./run.sh
   # OR
   python3 app.py
   ```

3. **Open in Browser**
   ```
   http://localhost:8088
   ```

---

## 📋 Features Overview

### 1. **Investor Profile Form**
Set your investment criteria:
- **Available Capital**: Your deposit + fees ($50k - $1M+)
- **Max Property Price**: Your borrowing capacity
- **Minimum Yield**: Required rental return (typically 3.5-5%)
- **Investment Horizon**: How long you'll hold (1-30 years)
- **Risk Tolerance**:
  - Conservative: Safety first (requires high risk buffer)
  - Balanced: Growth + safety
  - Aggressive: Maximum growth (accepts volatility)
- **Minimum ARPIS Score**: Quality threshold (70+ recommended)

### 2. **Suburb Rankings**
View matching suburbs ranked by ARPIS with:
- **ARPIS Score** (0-100): Overall investment quality
- **Component Scores** (0-10):
  - 🚀 Growth Momentum
  - 💰 Yield Quality
  - 🛡️ Risk Buffer
- **Traditional Metrics**: Price, yield, 3yr growth for comparison

### 3. **Detailed Suburb Analysis**
Click "View" on any suburb to see:
- **Full ARPIS Breakdown**: See exactly how the score is calculated
- **10-Year Property Value Projection**: Based on historical growth trends
- **10-Year Rental Income Forecast**: With break-even analysis
- **Upfront Costs**: Stamp duty + agent fees calculation
- **ARPIS vs Traditional Metrics**: Side-by-side comparison
- **Risk Warnings**: Yield traps, risky growth, oversupply alerts

### 4. **ARPIS vs Traditional Metrics Comparison**
Click "Show ARPIS vs Traditional Metrics" to see:
- **Yield Traps**: High yield but stagnant growth
- **Risky Growth**: High appreciation but dangerous volatility
- **Why ARPIS is Better**: Real examples of misleading traditional metrics

---

## 🎯 Example Use Cases

### Conservative Investor
**Profile:**
- Capital: $250,000
- Max Price: $900,000
- Min Yield: 4.0%
- Horizon: 15 years
- Risk: Conservative
- Min ARPIS: 70

**Expected Results:** 3-5 suburbs with high risk buffers (60-80/100), moderate growth (5-7%), stable yields (4-5%)

**Example Match:** Canberra City (ARPIS 72) - Government employment base, low volatility

---

### Growth-Focused Investor
**Profile:**
- Capital: $300,000
- Max Price: $1,200,000
- Min Yield: 3.0%
- Horizon: 10 years
- Risk: Aggressive
- Min ARPIS: 60

**Expected Results:** 8-12 suburbs with strong growth momentum (70-90/100), acceptable yields (3-4%), some volatility

**Example Match:** Kellyville NSW (ARPIS 68) - Infrastructure boom, 12% 3yr growth

---

### Cash Flow Investor
**Profile:**
- Capital: $150,000
- Max Price: $650,000
- Min Yield: 4.5%
- Horizon: 5 years
- Risk: Balanced
- Min ARPIS: 55

**Expected Results:** 4-6 suburbs with excellent yield quality (70-90/100), moderate growth, affordable entry

**Example Match:** Adelaide Norwood (ARPIS 61) - 5.1% yield, 6.5% growth, $725k price

---

## 📊 Understanding Your Results

### ARPIS Score Interpretation
- **85-100**: Exceptional (rare combo of growth + yield + safety)
- **70-84**: Strong Buy (top quartile opportunity)
- **50-69**: Consider (requires due diligence)
- **30-49**: Weak (wait for fundamentals to improve)
- **0-29**: Avoid (high risk, poor fundamentals)

### Component Scores (0-10 scale)
- **Growth Momentum**:
  - 8-10: Hot market (8-12% annual growth, accelerating)
  - 5-7: Steady growth (4-7% annually)
  - 2-4: Flat market (sub-3% growth)
  - 0-1: Declining

- **Yield Quality**:
  - 8-10: Excellent cashflow (4.5%+ yield, rents rising)
  - 5-7: Serviceable (3.5-4.5% yield)
  - 2-4: Marginal (sub-3.5% yield)
  - 0-1: Negative cashflow risk

- **Risk Buffer**:
  - 8-10: Bulletproof (<5% COVID drawdown, diverse economy)
  - 5-7: Stable (blue-chip suburbs)
  - 2-4: Volatile (10-15% price swings)
  - 0-1: High risk (boom/bust cycles)

### Break-Even Analysis
The charts show when your total return (capital gain + net rental income - upfront costs) becomes positive.

**Good:** Break-even in 3-5 years
**Acceptable:** Break-even in 6-8 years
**Concerning:** Break-even 9+ years or never

---

## ⚠️ Important Warnings

### Yield Trap Alert
**Symptom:** Gross Yield > 5% BUT 3yr Growth < 3%

**Example:** Mining towns with high yields (6%+) but falling prices (-2% to +1%)

**ARPIS Catch:** Growth Momentum score reveals the stagnation (20-40/100)

---

### Risky Growth Alert
**Symptom:** 3yr Growth > 7% BUT Risk Buffer < 4/10

**Example:** Tourism-dependent areas with boom/bust cycles (Gold Coast oversupply zones)

**ARPIS Catch:** Risk Buffer score flags volatility (30-50/100)

---

### Oversupply Warning
**Symptom:** Days on Market > 60, Vacancy > 4%

**Example:** Melbourne Docklands (oversupply of apartments, weak rental demand)

**ARPIS Catch:** Yield Quality score penalizes high vacancy (30-50/100)

---

## 🔍 Data Sources (Production)

This prototype uses **mock data**. For live deployment, integrate:

1. **CoreLogic RP Data** ($$$)
   - Property prices, sales volumes
   - Rental data, vacancy rates
   - Days on market trends

2. **Domain/REA API** ($$)
   - Real-time listing data
   - Auction clearance rates
   - Rental bond lodgements

3. **ABS (Free)** ✅
   - Employment by industry (SA2 level)
   - Building approvals
   - Demographic trends

4. **SQM Research** ($)
   - Vacancy rates (most accurate)
   - Rental yield benchmarks

---

## 🛠️ Customization

### Adjust ARPIS Weightings
Edit `app.py` line 22-24:
```python
arpis = (growth_momentum * 40) + (yield_quality * 35) + (risk_buffer * 25)
```

**Conservative Investors:** Increase risk_buffer to 35%, reduce growth to 30%
**Aggressive Investors:** Increase growth to 50%, reduce risk to 15%

### Add New Suburbs
Edit `data/suburbs.json` and add entries with all required fields.

### Change Interest Rate Assumptions
Edit `dashboard.js` line 326:
```javascript
interest_rate: 0.065,  // 6.5% → Change to current market rate
```

---

## 📞 Support

**Issues:** See `README.md` for detailed ARPIS methodology

**Data Questions:** All data is simulated for demonstration

**Feature Requests:** This is a prototype - extend as needed!

---

**Built for Australian residential property investors who value data over hype.**
