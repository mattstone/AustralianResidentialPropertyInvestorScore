// MicroBurbs Dashboard - Vanilla JavaScript
// Australian Property Investment Dashboard with ARPIS scoring

// State management
let currentSuburbs = [];
let selectedSuburb = null;
let projectionChart = null;
let rentalChart = null;
let currentSort = { column: null, direction: 'asc' };

// DOM Elements
const profileForm = document.getElementById('profileForm');
const resultsSummary = document.getElementById('resultsSummary');
const suburbsTable = document.getElementById('suburbsTable');
const suburbsTableBody = document.getElementById('suburbsTableBody');
const suburbModal = document.getElementById('suburbModal');
const comparisonModal = document.getElementById('comparisonModal');
const showComparisonBtn = document.getElementById('showComparisonBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('MicroBurbs Dashboard initialized');

    // Form submission
    profileForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await searchSuburbs();
    });

    // Comparison button
    showComparisonBtn.addEventListener('click', async () => {
        await showComparison();
    });

    // Modal close buttons
    const closeButtons = document.querySelectorAll('.close');
    closeButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').style.display = 'none';
        });
    });

    // Click outside modal to close
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });

    // Add sorting event listeners to table headers
    const sortableHeaders = document.querySelectorAll('th.sortable');
    sortableHeaders.forEach(header => {
        header.addEventListener('click', () => {
            const sortColumn = header.getAttribute('data-sort');
            sortTable(sortColumn);
        });
    });

    // Auto-search on page load with default values
    console.log('Running initial search with default values...');
    searchSuburbs();
});

// Search for matching suburbs
async function searchSuburbs() {
    const formData = new FormData(profileForm);
    const params = new URLSearchParams();

    // Map form fields to API parameters
    const maxPrice = formData.get('maxPrice');
    const minYield = formData.get('minYield');
    const riskTolerance = formData.get('riskTolerance');
    const minArpis = formData.get('minArpis');
    const state = formData.get('state');
    const city = formData.get('city');

    if (maxPrice) params.append('max_price', maxPrice);
    if (minYield) params.append('min_yield', minYield);
    if (riskTolerance) params.append('risk_tolerance', riskTolerance);
    if (minArpis) params.append('min_arpis', minArpis);
    if (state) params.append('state', state);
    if (city && city.trim()) params.append('city', city.trim());

    try {
        const response = await fetch(`/api/suburbs?${params.toString()}`);
        const data = await response.json();

        currentSuburbs = data;
        displayResults(data);
    } catch (error) {
        console.error('Error fetching suburbs:', error);
        alert('Error loading suburb data. Please try again.');
    }
}

// Display search results
function displayResults(suburbs) {
    if (suburbs.length === 0) {
        resultsSummary.style.display = 'block';
        suburbsTable.style.display = 'none';
        document.getElementById('matchCount').textContent = '0';
        return;
    }

    // Show results
    resultsSummary.style.display = 'block';
    suburbsTable.style.display = 'block';

    // Update summary stats
    document.getElementById('matchCount').textContent = suburbs.length;

    const avgArpis = suburbs.reduce((sum, s) => sum + s.arpis, 0) / suburbs.length;
    const avgPrice = suburbs.reduce((sum, s) => sum + s.median_price, 0) / suburbs.length;
    const avgYield = suburbs.reduce((sum, s) => sum + s.traditional_metrics.gross_yield, 0) / suburbs.length;
    const avgGrowth = suburbs.reduce((sum, s) => sum + s.traditional_metrics.price_growth_3yr, 0) / suburbs.length;

    document.getElementById('avgArpis').textContent = avgArpis.toFixed(1);
    document.getElementById('avgPrice').textContent = '$' + Math.round(avgPrice).toLocaleString();
    document.getElementById('avgYield').textContent = avgYield.toFixed(2) + '%';
    document.getElementById('avgGrowth').textContent = avgGrowth.toFixed(1) + '%';

    // Populate table
    suburbsTableBody.innerHTML = '';
    suburbs.forEach((suburb, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${index + 1}</td>
            <td>
                <strong>${suburb.name}</strong><br>
                <small style="color: #7f8c8d;">${suburb.city}, ${suburb.state}</small>
            </td>
            <td>
                <span class="arpis-badge ${getArpisBadgeClass(suburb.arpis)}">
                    ${suburb.arpis}
                </span>
            </td>
            <td>
                <span class="component-score ${getScoreClass(suburb.growth_momentum)}">
                    ${(suburb.growth_momentum * 10).toFixed(1)}
                </span>
            </td>
            <td>
                <span class="component-score ${getScoreClass(suburb.yield_quality)}">
                    ${(suburb.yield_quality * 10).toFixed(1)}
                </span>
            </td>
            <td>
                <span class="component-score ${getScoreClass(suburb.risk_buffer)}">
                    ${(suburb.risk_buffer * 10).toFixed(1)}
                </span>
            </td>
            <td>$${suburb.median_price.toLocaleString()}</td>
            <td>${suburb.traditional_metrics.gross_yield.toFixed(2)}%</td>
            <td>${suburb.traditional_metrics.price_growth_3yr}%</td>
            <td>
                <button class="btn btn-secondary btn-small" onclick="showSuburbDetail(${suburb.id})">
                    View
                </button>
            </td>
        `;
        suburbsTableBody.appendChild(row);
    });
}

// Sort table by column
function sortTable(column) {
    // Toggle sort direction if clicking same column
    if (currentSort.column === column) {
        currentSort.direction = currentSort.direction === 'asc' ? 'desc' : 'asc';
    } else {
        currentSort.column = column;
        currentSort.direction = 'asc';
    }

    // Update header visual indicators
    const sortableHeaders = document.querySelectorAll('th.sortable');
    sortableHeaders.forEach(header => {
        header.classList.remove('sort-asc', 'sort-desc');
        if (header.getAttribute('data-sort') === column) {
            header.classList.add(currentSort.direction === 'asc' ? 'sort-asc' : 'sort-desc');
        }
    });

    // Sort the suburbs array
    const sortedSuburbs = [...currentSuburbs].sort((a, b) => {
        let aVal, bVal;

        // Get values based on column
        switch(column) {
            case 'name':
                aVal = a.name.toLowerCase();
                bVal = b.name.toLowerCase();
                return currentSort.direction === 'asc'
                    ? aVal.localeCompare(bVal)
                    : bVal.localeCompare(aVal);

            case 'arpis':
                aVal = a.arpis;
                bVal = b.arpis;
                break;

            case 'growth_momentum':
                aVal = a.growth_momentum;
                bVal = b.growth_momentum;
                break;

            case 'yield_quality':
                aVal = a.yield_quality;
                bVal = b.yield_quality;
                break;

            case 'risk_buffer':
                aVal = a.risk_buffer;
                bVal = b.risk_buffer;
                break;

            case 'median_price':
                aVal = a.median_price;
                bVal = b.median_price;
                break;

            case 'gross_yield':
                aVal = a.traditional_metrics.gross_yield;
                bVal = b.traditional_metrics.gross_yield;
                break;

            case 'price_growth_3yr':
                aVal = parseFloat(a.traditional_metrics.price_growth_3yr);
                bVal = parseFloat(b.traditional_metrics.price_growth_3yr);
                break;

            default:
                return 0;
        }

        // Numeric comparison
        if (currentSort.direction === 'asc') {
            return aVal - bVal;
        } else {
            return bVal - aVal;
        }
    });

    // Re-render table with sorted data
    displayResults(sortedSuburbs);
}

// Show suburb detail modal
async function showSuburbDetail(suburbId) {
    try {
        const response = await fetch(`/api/suburb/${suburbId}`);
        const suburb = await response.json();

        selectedSuburb = suburb;
        renderSuburbDetail(suburb);
        suburbModal.style.display = 'block';

        // Load projections
        await loadProjections(suburbId);
    } catch (error) {
        console.error('Error loading suburb detail:', error);
        alert('Error loading suburb details. Please try again.');
    }
}

// Render suburb detail
function renderSuburbDetail(suburb) {
    const detailHTML = `
        <div class="suburb-header">
            <div class="suburb-title">
                <h3>${suburb.name}, ${suburb.city}</h3>
                <p class="suburb-location">${suburb.state} ${suburb.postcode} | ${suburb.distance_cbd_km}km from CBD</p>
            </div>
            <div>
                <span class="arpis-badge ${getArpisBadgeClass(suburb.arpis)}" style="font-size: 2rem; padding: 10px 20px;">
                    ARPIS: ${suburb.arpis}
                </span>
            </div>
        </div>

        <div class="arpis-detail">
            <div class="metric-card">
                <h4>🚀 Growth Momentum</h4>
                <div class="metric-value ${getScoreClass(suburb.growth_momentum).replace('component-score ', '')}">
                    ${(suburb.growth_momentum * 100).toFixed(1)}
                </div>
                <p class="metric-description">
                    3yr growth: ${suburb.details.price_growth_3yr}% |
                    Momentum: ${suburb.details.momentum_factor}x
                </p>
            </div>

            <div class="metric-card">
                <h4>💰 Yield Quality</h4>
                <div class="metric-value ${getScoreClass(suburb.yield_quality).replace('component-score ', '')}">
                    ${(suburb.yield_quality * 100).toFixed(1)}
                </div>
                <p class="metric-description">
                    Current yield: ${suburb.details.current_yield}% |
                    Rental growth: ${suburb.details.rental_growth_3yr}%
                </p>
            </div>

            <div class="metric-card">
                <h4>🛡️ Risk Buffer</h4>
                <div class="metric-value ${getScoreClass(suburb.risk_buffer).replace('component-score ', '')}">
                    ${(suburb.risk_buffer * 100).toFixed(1)}
                </div>
                <p class="metric-description">
                    COVID drawdown: ${suburb.details.covid_drawdown}% |
                    Stability: ${suburb.details.stability_score.toFixed(2)}
                </p>
            </div>
        </div>

        <h3 style="margin-top: 30px; margin-bottom: 15px;">Financial Projections</h3>
        <div class="charts-container">
            <div class="chart-wrapper">
                <h4>10-Year Property Value & Equity Projection</h4>
                <canvas id="projectionChart"></canvas>
            </div>

            <div class="chart-wrapper">
                <h4>10-Year Rental Income & Cashflow</h4>
                <canvas id="rentalChart"></canvas>
            </div>
        </div>

        <h3 style="margin-top: 30px; margin-bottom: 15px;">Traditional Metrics vs ARPIS</h3>
        <div class="comparison-grid">
            <div class="comparison-card">
                <h4>Traditional View</h4>
                <div class="comparison-metric">
                    <span class="metric-name">Gross Yield</span>
                    <span class="metric-val">${suburb.traditional_metrics.gross_yield.toFixed(2)}%</span>
                </div>
                <div class="comparison-metric">
                    <span class="metric-name">3-Year Growth</span>
                    <span class="metric-val">${suburb.traditional_metrics.price_growth_3yr}%</span>
                </div>
                <div class="comparison-metric">
                    <span class="metric-name">Median Price</span>
                    <span class="metric-val">$${suburb.traditional_metrics.median_price.toLocaleString()}</span>
                </div>
                <div class="comparison-metric">
                    <span class="metric-name">Vacancy Rate</span>
                    <span class="metric-val">${suburb.traditional_metrics.vacancy_rate}%</span>
                </div>
                <div class="comparison-metric">
                    <span class="metric-name">Days on Market</span>
                    <span class="metric-val">${suburb.traditional_metrics.days_on_market} days</span>
                </div>
            </div>

            <div class="comparison-card">
                <h4>ARPIS Insight</h4>
                <p><strong>Why ARPIS is better:</strong></p>
                <ul style="margin-top: 10px; line-height: 1.8;">
                    <li>Combines yield + growth + safety in one score</li>
                    <li>Tracks momentum (recent vs historical trends)</li>
                    <li>Tests recession resilience (COVID drawdown)</li>
                    <li>Evaluates economic diversity (not just current stats)</li>
                    <li>Forward-looking vs backward-looking</li>
                </ul>
                ${getArpisWarnings(suburb)}
            </div>
        </div>
    `;

    document.getElementById('suburbDetail').innerHTML = detailHTML;
}

// Load financial projections
async function loadProjections(suburbId) {
    const capital = parseInt(document.getElementById('capital').value);
    const maxPrice = parseInt(document.getElementById('maxPrice').value);

    // Calculate loan amount (80% LVR assumption)
    const loanAmount = maxPrice * 0.8;
    const deposit = maxPrice * 0.2;

    try {
        const response = await fetch(`/api/suburb/${suburbId}/projections`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                investment_amount: deposit,
                loan_amount: loanAmount,
                interest_rate: 0.065,  // 6.5% interest rate
                years: 10
            })
        });

        const data = await response.json();
        renderProjectionCharts(data);
    } catch (error) {
        console.error('Error loading projections:', error);
    }
}

// Render projection charts
function renderProjectionCharts(data) {
    const years = data.projections.map(p => `Year ${p.year}`);
    const propertyValues = data.projections.map(p => p.property_value);
    const equity = data.projections.map(p => p.equity);
    const rentalIncome = data.projections.map(p => p.annual_rent_income);
    const netCashflow = data.projections.map(p => p.net_cashflow);
    const totalReturn = data.projections.map(p => p.total_return);

    // Destroy existing charts
    if (projectionChart) projectionChart.destroy();
    if (rentalChart) rentalChart.destroy();

    // Property Value Chart
    const ctx1 = document.getElementById('projectionChart').getContext('2d');
    projectionChart = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: years,
            datasets: [
                {
                    label: 'Property Value',
                    data: propertyValues,
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52, 152, 219, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Your Equity',
                    data: equity,
                    borderColor: '#2ecc71',
                    backgroundColor: 'rgba(46, 204, 113, 0.1)',
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Total Return',
                    data: totalReturn,
                    borderColor: '#f39c12',
                    backgroundColor: 'rgba(243, 156, 18, 0.1)',
                    fill: false,
                    borderDash: [5, 5],
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                title: {
                    display: true,
                    text: data.break_even_year
                        ? `Break-even at Year ${data.break_even_year}`
                        : 'No break-even within 10 years',
                    color: data.break_even_year && data.break_even_year <= 5 ? '#2ecc71' : '#e74c3c',
                    font: { size: 14, weight: 'bold' }
                },
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (value) => '$' + (value / 1000) + 'k'
                    }
                }
            }
        }
    });

    // Rental Income Chart
    const ctx2 = document.getElementById('rentalChart').getContext('2d');
    rentalChart = new Chart(ctx2, {
        type: 'bar',
        data: {
            labels: years,
            datasets: [
                {
                    label: 'Annual Rental Income',
                    data: rentalIncome,
                    backgroundColor: '#2ecc71',
                    order: 2
                },
                {
                    label: 'Net Cashflow (Rent - Interest)',
                    data: netCashflow,
                    type: 'line',
                    borderColor: '#e74c3c',
                    backgroundColor: 'rgba(231, 76, 60, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    order: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                title: {
                    display: true,
                    text: `Upfront Costs: $${data.upfront_costs.total.toLocaleString()} (Stamp: $${data.upfront_costs.stamp_duty.toLocaleString()})`,
                    font: { size: 12 },
                    color: '#7f8c8d'
                },
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    ticks: {
                        callback: (value) => '$' + (value / 1000) + 'k'
                    }
                }
            }
        }
    });
}

// Show comparison modal
async function showComparison() {
    try {
        const response = await fetch('/api/compare');
        const data = await response.json();

        renderComparison(data);
        comparisonModal.style.display = 'block';
    } catch (error) {
        console.error('Error loading comparison:', error);
        alert('Error loading comparison data. Please try again.');
    }
}

// Render comparison view
function renderComparison(data) {
    const yieldTraps = data.filter(d => d.warnings.yield_trap);
    const riskyGrowth = data.filter(d => d.warnings.risky_growth);

    const comparisonHTML = `
        <div class="comparison-section">
            <h3>⚠️ Yield Traps: High Yield but Low Growth</h3>
            <p style="margin-bottom: 20px; color: #7f8c8d;">
                Traditional investors see high yields and buy. ARPIS reveals the full picture.
            </p>
            <table>
                <thead>
                    <tr>
                        <th>Suburb</th>
                        <th>Gross Yield</th>
                        <th>3yr Growth</th>
                        <th>ARPIS</th>
                        <th>Why ARPIS is Better</th>
                    </tr>
                </thead>
                <tbody>
                    ${yieldTraps.slice(0, 5).map(s => `
                        <tr>
                            <td><strong>${s.name}</strong>, ${s.city}</td>
                            <td style="color: #2ecc71; font-weight: bold;">${s.traditional_metrics.gross_yield.toFixed(2)}%</td>
                            <td style="color: #e74c3c;">${s.traditional_metrics.price_growth_3yr}%</td>
                            <td><span class="arpis-badge ${getArpisBadgeClass(s.arpis)}">${s.arpis}</span></td>
                            <td>
                                <small>
                                    Growth Momentum: ${(s.arpis_components.growth_momentum * 10).toFixed(1)}/10 (weak)<br>
                                    Risk Buffer: ${(s.arpis_components.risk_buffer * 10).toFixed(1)}/10<br>
                                    <strong>Verdict:</strong> High yield masking stagnant market
                                </small>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>

        <div class="comparison-section" style="margin-top: 40px;">
            <h3>🎢 Risky Growth: High Growth but High Volatility</h3>
            <p style="margin-bottom: 20px; color: #7f8c8d;">
                Traditional investors chase growth. ARPIS evaluates downside risk.
            </p>
            <table>
                <thead>
                    <tr>
                        <th>Suburb</th>
                        <th>3yr Growth</th>
                        <th>Risk Buffer</th>
                        <th>ARPIS</th>
                        <th>Why ARPIS is Better</th>
                    </tr>
                </thead>
                <tbody>
                    ${riskyGrowth.slice(0, 5).map(s => `
                        <tr>
                            <td><strong>${s.name}</strong>, ${s.city}</td>
                            <td style="color: #2ecc71; font-weight: bold;">${s.traditional_metrics.price_growth_3yr}%</td>
                            <td style="color: #e74c3c;">${(s.arpis_components.risk_buffer * 10).toFixed(1)}/10</td>
                            <td><span class="arpis-badge ${getArpisBadgeClass(s.arpis)}">${s.arpis}</span></td>
                            <td>
                                <small>
                                    Volatility: High<br>
                                    COVID Drawdown: Significant<br>
                                    <strong>Verdict:</strong> Boom/bust cycle risk
                                </small>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>

        <div class="warning-box" style="margin-top: 40px;">
            <h4>📊 The ARPIS Advantage</h4>
            <p style="margin-top: 10px;">
                <strong>Traditional metrics show snapshots.</strong> ARPIS reveals trends, tests resilience, and balances growth/yield/safety.
            </p>
            <ul style="margin-top: 15px; line-height: 1.8;">
                <li><strong>Momentum indicators</strong> catch turning points 6-12 months early</li>
                <li><strong>COVID stress test</strong> reveals which suburbs survive downturns</li>
                <li><strong>Economic diversity</strong> predicts long-term stability</li>
                <li><strong>Yield quality vs gross yield</strong> accounts for vacancy and rental growth</li>
            </ul>
        </div>
    `;

    document.getElementById('comparisonContent').innerHTML = comparisonHTML;
}

// Helper: Get ARPIS badge CSS class
function getArpisBadgeClass(arpis) {
    if (arpis >= 85) return 'arpis-exceptional';
    if (arpis >= 70) return 'arpis-strong';
    if (arpis >= 50) return 'arpis-moderate';
    if (arpis >= 30) return 'arpis-weak';
    return 'arpis-poor';
}

// Helper: Get component score CSS class
function getScoreClass(score) {
    if (score >= 0.7) return 'score-high';
    if (score >= 0.4) return 'score-medium';
    return 'score-low';
}

// Helper: Get ARPIS warnings for suburb detail
function getArpisWarnings(suburb) {
    const warnings = [];

    if (suburb.traditional_metrics.gross_yield > 5.0 && suburb.traditional_metrics.price_growth_3yr < 3.0) {
        warnings.push('⚠️ <strong>Yield Trap Alert:</strong> High yield but weak growth momentum');
    }

    if (suburb.traditional_metrics.price_growth_3yr > 7.0 && suburb.risk_buffer < 0.4) {
        warnings.push('⚠️ <strong>Risky Growth:</strong> High appreciation but low risk buffer');
    }

    if (suburb.vacancy_rate > 3.5) {
        warnings.push('⚠️ <strong>High Vacancy:</strong> Oversupply or weak rental demand');
    }

    if (suburb.days_on_market > 50) {
        warnings.push('⚠️ <strong>Slow Market:</strong> Properties sitting unsold');
    }

    if (warnings.length === 0) {
        return '<div class="warning-box" style="background-color: #d5f4e6; border-left-color: #2ecc71;"><strong>✅ Strong Fundamentals:</strong> No major warnings detected</div>';
    }

    return `<div class="warning-box">${warnings.join('<br>')}</div>`;
}

// Expose functions to global scope for onclick handlers
window.showSuburbDetail = showSuburbDetail;
window.showComparison = showComparison;
