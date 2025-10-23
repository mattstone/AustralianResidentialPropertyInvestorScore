"""
MicroBurbs Test Suite

Comprehensive tests for the ARPIS calculation engine and API endpoints.

Copyright (c) 2025 Matthieu Stone
"""

import unittest
import json
from app import app, calculate_arpis, calculate_financial_projections


class TestARPISCalculation(unittest.TestCase):
    """Test suite for ARPIS calculation logic"""

    def setUp(self):
        """Load sample suburb data for testing"""
        with open('data/suburbs.json', 'r') as f:
            self.suburbs = json.load(f)
        self.sample_suburb = self.suburbs[0]

    def test_arpis_score_range(self):
        """Test that ARPIS scores are within valid range (0-100)"""
        for suburb in self.suburbs[:10]:  # Test first 10 suburbs
            result = calculate_arpis(suburb)
            arpis = result['arpis']
            self.assertGreaterEqual(arpis, 0, f"{suburb['name']} ARPIS below 0")
            self.assertLessEqual(arpis, 100, f"{suburb['name']} ARPIS above 100")

    def test_arpis_components_exist(self):
        """Test that all ARPIS components are calculated"""
        result = calculate_arpis(self.sample_suburb)

        required_keys = [
            'arpis', 'growth_momentum', 'yield_quality', 'risk_buffer', 'details'
        ]

        for key in required_keys:
            self.assertIn(key, result, f"Missing key: {key}")

    def test_component_scores_range(self):
        """Test that component scores are within 0-1 range"""
        result = calculate_arpis(self.sample_suburb)

        components = ['growth_momentum', 'yield_quality', 'risk_buffer']
        for component in components:
            score = result[component]
            self.assertGreaterEqual(score, 0, f"{component} below 0")
            self.assertLessEqual(score, 1, f"{component} above 1")

    def test_high_yield_low_growth_detection(self):
        """Test that yield trap scenarios have low growth momentum"""
        # Create a yield trap scenario
        yield_trap_suburb = {
            **self.sample_suburb,
            'median_price': 500000,
            'weekly_rent': 500,  # 5.2% gross yield
            'price_3yr_ago': 510000,  # Negative growth
            'price_6mo_ago': 502000,
            'price_12mo_ago': 505000,
            'price_18mo_ago': 508000,
        }

        result = calculate_arpis(yield_trap_suburb)

        # Yield traps should have low growth momentum despite high yield
        self.assertLess(result['growth_momentum'], 0.3,
                       "Yield trap should have low growth momentum")

    def test_high_growth_low_safety_detection(self):
        """Test that risky growth scenarios have low risk buffer"""
        # Create risky growth scenario
        risky_suburb = {
            **self.sample_suburb,
            'median_price': 1000000,
            'price_3yr_ago': 700000,  # 12.6% annual growth
            'price_6mo_ago': 950000,
            'price_volatility': 0.18,  # High volatility
            'covid_peak_price': 1050000,
            'covid_low_price': 850000,  # -19% drawdown
        }

        result = calculate_arpis(risky_suburb)

        # High growth + high volatility should result in low risk buffer
        self.assertLess(result['risk_buffer'], 0.5,
                       "Risky growth should have low risk buffer")

    def test_arpis_formula_weightings(self):
        """Test that ARPIS formula uses correct weightings (40/35/25)"""
        result = calculate_arpis(self.sample_suburb)

        # Manually calculate ARPIS with known weightings
        expected_arpis = (
            result['growth_momentum'] * 40 +
            result['yield_quality'] * 35 +
            result['risk_buffer'] * 25
        )

        self.assertAlmostEqual(result['arpis'], expected_arpis, places=1,
                             msg="ARPIS weightings incorrect")

    def test_growth_details_calculated(self):
        """Test that growth details are correctly calculated"""
        result = calculate_arpis(self.sample_suburb)
        details = result['details']

        # Test 3-year growth calculation
        expected_growth = ((self.sample_suburb['median_price'] /
                          self.sample_suburb['price_3yr_ago']) ** (1/3) - 1) * 100
        self.assertAlmostEqual(float(details['price_growth_3yr']), expected_growth, places=1)

        # Test current yield exists
        self.assertGreater(details['current_yield'], 0)
        self.assertIn('rental_growth_3yr', details)


class TestFinancialProjections(unittest.TestCase):
    """Test suite for financial projection calculations"""

    def setUp(self):
        """Load sample suburb data"""
        with open('data/suburbs.json', 'r') as f:
            self.suburbs = json.load(f)
        self.sample_suburb = self.suburbs[0]

    def test_projection_years(self):
        """Test that projections generate correct number of years"""
        years = 10
        result = calculate_financial_projections(
            self.sample_suburb,
            investment_amount=200000,
            loan_amount=800000,
            interest_rate=0.065,
            years=years
        )

        # Projections include year 0, so length is years + 1
        self.assertEqual(len(result['projections']), years + 1)

    def test_stamp_duty_calculation(self):
        """Test stamp duty is calculated correctly"""
        result = calculate_financial_projections(
            self.sample_suburb,
            investment_amount=200000,
            loan_amount=800000,
            interest_rate=0.065,
            years=10
        )

        expected_stamp_duty = self.sample_suburb['median_price'] * self.sample_suburb['stamp_duty_rate']
        self.assertAlmostEqual(result['upfront_costs']['stamp_duty'],
                             expected_stamp_duty, places=0)

    def test_property_value_growth(self):
        """Test property value grows over time"""
        result = calculate_financial_projections(
            self.sample_suburb,
            investment_amount=200000,
            loan_amount=800000,
            interest_rate=0.065,
            years=10
        )

        projections = result['projections']

        # Property value should increase year over year (for positive growth)
        growth_rate = ((self.sample_suburb['median_price'] /
                       self.sample_suburb['price_3yr_ago']) ** (1/3) - 1)

        if growth_rate > 0:
            for i in range(1, len(projections)):
                self.assertGreater(projections[i]['property_value'],
                                 projections[i-1]['property_value'],
                                 "Property value should increase")

    def test_rental_income_growth(self):
        """Test rental income grows over time"""
        result = calculate_financial_projections(
            self.sample_suburb,
            investment_amount=200000,
            loan_amount=800000,
            interest_rate=0.065,
            years=10
        )

        projections = result['projections']

        # Rental income should increase year over year
        rental_growth = ((self.sample_suburb['weekly_rent'] /
                         self.sample_suburb['rent_3yr_ago']) ** (1/3) - 1)

        if rental_growth > 0:
            for i in range(1, len(projections)):
                self.assertGreater(projections[i]['annual_rent_income'],
                                 projections[i-1]['annual_rent_income'],
                                 "Rental income should increase")

    def test_break_even_detection(self):
        """Test break-even year is detected correctly"""
        result = calculate_financial_projections(
            self.sample_suburb,
            investment_amount=200000,
            loan_amount=800000,
            interest_rate=0.065,
            years=10
        )

        if result['break_even_year']:
            # Verify that total return is positive at break-even year
            break_even_proj = result['projections'][result['break_even_year']]
            self.assertGreaterEqual(break_even_proj['total_return'], 0,
                                  "Total return should be positive at break-even")


class TestAPIEndpoints(unittest.TestCase):
    """Test suite for API endpoints"""

    def setUp(self):
        """Set up test client"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_home_page(self):
        """Test home page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'MicroBurbs', response.data)

    def test_get_all_suburbs(self):
        """Test GET /api/suburbs returns data"""
        response = self.client.get('/api/suburbs')
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0, "Should return suburbs")

    def test_filter_by_max_price(self):
        """Test filtering suburbs by max price"""
        max_price = 1000000
        response = self.client.get(f'/api/suburbs?max_price={max_price}')
        data = json.loads(response.data)

        for suburb in data:
            self.assertLessEqual(suburb['median_price'], max_price,
                               f"{suburb['name']} exceeds max price")

    def test_filter_by_min_yield(self):
        """Test filtering suburbs by minimum yield"""
        min_yield = 4.0
        response = self.client.get(f'/api/suburbs?min_yield={min_yield}')
        data = json.loads(response.data)

        for suburb in data:
            self.assertGreaterEqual(suburb['traditional_metrics']['gross_yield'], min_yield,
                                  f"{suburb['name']} below min yield")

    def test_filter_by_min_arpis(self):
        """Test filtering suburbs by minimum ARPIS"""
        min_arpis = 60
        response = self.client.get(f'/api/suburbs?min_arpis={min_arpis}')
        data = json.loads(response.data)

        for suburb in data:
            self.assertGreaterEqual(suburb['arpis'], min_arpis,
                                  f"{suburb['name']} below min ARPIS")

    def test_risk_tolerance_filtering(self):
        """Test conservative risk tolerance filtering"""
        response = self.client.get('/api/suburbs?risk_tolerance=conservative')
        data = json.loads(response.data)

        for suburb in data:
            # Conservative should require high risk buffer
            self.assertGreaterEqual(suburb['risk_buffer'], 0.6,
                                  f"{suburb['name']} insufficient risk buffer for conservative")

    def test_get_suburb_by_id(self):
        """Test GET /api/suburb/<id> returns specific suburb"""
        suburb_id = 1
        response = self.client.get(f'/api/suburb/{suburb_id}')
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.data)
        self.assertEqual(data['id'], suburb_id)
        self.assertIn('arpis', data)

    def test_get_suburb_invalid_id(self):
        """Test GET /api/suburb/<id> with invalid ID returns 404"""
        response = self.client.get('/api/suburb/99999')
        self.assertEqual(response.status_code, 404)

    def test_suburb_projections(self):
        """Test POST /api/suburb/<id>/projections"""
        suburb_id = 1
        projection_data = {
            'investment_amount': 200000,
            'loan_amount': 800000,
            'interest_rate': 0.065,
            'years': 10
        }

        response = self.client.post(
            f'/api/suburb/{suburb_id}/projections',
            data=json.dumps(projection_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)

        self.assertIn('projections', data)
        self.assertIn('upfront_costs', data)
        # Projections include year 0
        self.assertEqual(len(data['projections']), 11)

    def test_comparison_endpoint(self):
        """Test GET /api/compare returns comparison data"""
        response = self.client.get('/api/compare')
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.data)
        self.assertIsInstance(data, list)

        # Check that suburbs have warning flags
        for suburb in data[:5]:
            self.assertIn('warnings', suburb)
            self.assertIn('yield_trap', suburb['warnings'])
            self.assertIn('risky_growth', suburb['warnings'])


class TestDataIntegrity(unittest.TestCase):
    """Test suite for data validation"""

    def setUp(self):
        """Load suburb data"""
        with open('data/suburbs.json', 'r') as f:
            self.suburbs = json.load(f)

    def test_all_suburbs_have_required_fields(self):
        """Test that all suburbs have required data fields"""
        required_fields = [
            'id', 'name', 'city', 'state', 'postcode', 'median_price',
            'weekly_rent', 'price_3yr_ago', 'rent_3yr_ago', 'vacancy_rate',
            'days_on_market', 'price_volatility', 'covid_peak_price',
            'covid_low_price', 'employment_diversity', 'stamp_duty_rate',
            'price_6mo_ago', 'price_12mo_ago', 'price_18mo_ago'
        ]

        for suburb in self.suburbs:
            for field in required_fields:
                self.assertIn(field, suburb,
                            f"{suburb.get('name', 'Unknown')} missing field: {field}")

    def test_prices_are_positive(self):
        """Test that all price values are positive"""
        for suburb in self.suburbs:
            self.assertGreater(suburb['median_price'], 0,
                             f"{suburb['name']} has invalid median_price")
            self.assertGreater(suburb['weekly_rent'], 0,
                             f"{suburb['name']} has invalid weekly_rent")

    def test_rates_are_valid(self):
        """Test that percentage rates are within valid ranges"""
        for suburb in self.suburbs:
            self.assertGreaterEqual(suburb['vacancy_rate'], 0)
            self.assertLess(suburb['vacancy_rate'], 100)

            self.assertGreater(suburb['stamp_duty_rate'], 0)
            self.assertLess(suburb['stamp_duty_rate'], 0.1)  # Max 10%

    def test_unique_suburb_ids(self):
        """Test that all suburb IDs are unique"""
        ids = [s['id'] for s in self.suburbs]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate suburb IDs found")


def run_tests():
    """Run all tests and print summary"""
    print("=" * 80)
    print("MicroBurbs Test Suite")
    print("Copyright (c) 2025 Matthieu Stone")
    print("=" * 80)
    print()

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestARPISCalculation))
    suite.addTests(loader.loadTestsFromTestCase(TestFinancialProjections))
    suite.addTests(loader.loadTestsFromTestCase(TestAPIEndpoints))
    suite.addTests(loader.loadTestsFromTestCase(TestDataIntegrity))

    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print()
    print("=" * 80)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 80)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
