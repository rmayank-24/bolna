"""
Unit tests for transcript parser
"""

import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.extractor import DataExtractor
from src.utils.validator import DataValidator


class TestDataExtractor(unittest.TestCase):
    """Test cases for DataExtractor"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = DataExtractor()
    
    def test_extract_home_loan(self):
        """Test extraction of home loan type"""
        text = "मुझे घर खरीदना है, तो home loan चाहिए।"
        result = self.extractor.extract_loan_type(text)
        self.assertEqual(result, "Home Loan")
    
    def test_extract_personal_loan(self):
        """Test extraction of personal loan type"""
        text = "मुझे personal loan चाहिए कुछ expenses के लिए।"
        result = self.extractor.extract_loan_type(text)
        self.assertEqual(result, "Personal Loan")
    
    def test_extract_vehicle_loan(self):
        """Test extraction of vehicle loan type"""
        text = "मुझे गाड़ी लेनी है। Car loan चाहिए।"
        result = self.extractor.extract_loan_type(text)
        self.assertEqual(result, "Vehicle Loan")
    
    def test_extract_income_thousands(self):
        """Test extraction of income in thousands"""
        text = "मेरी salary 75 हजार रुपये per month है।"
        result = self.extractor.extract_monthly_income(text)
        self.assertEqual(result, 75000)
    
    def test_extract_income_lakhs(self):
        """Test extraction of income in lakhs"""
        text = "मेरी monthly income 1.2 lakh है।"
        result = self.extractor.extract_monthly_income(text)
        self.assertEqual(result, 120000)
    
    def test_extract_income_direct(self):
        """Test extraction of direct income value"""
        text = "मैं महीने में 45000 कमाती हूं।"
        result = self.extractor.extract_monthly_income(text)
        self.assertEqual(result, 45000)
    
    def test_extract_salaried(self):
        """Test extraction of salaried income source"""
        text = "मैं salaried हूं। एक IT company में काम करता हूं।"
        result = self.extractor.extract_income_source(text)
        self.assertEqual(result, "Salaried")
    
    def test_extract_self_employed(self):
        """Test extraction of self-employed income source"""
        text = "मेरा खुद का boutique है। मैं self-employed हूं।"
        result = self.extractor.extract_income_source(text)
        self.assertEqual(result, "Self-employed")
    
    def test_extract_pincode(self):
        """Test extraction of pincode"""
        text = "मेरा address है Delhi, pincode 110001।"
        result = self.extractor.extract_pincode(text)
        self.assertEqual(result, "110001")
    
    def test_extract_address(self):
        """Test extraction of complete address"""
        text = "मैं B-42, Koramangala, Bangalore में रहता हूं। Pincode 560034।"
        result = self.extractor.extract_address(text)
        self.assertIsNotNone(result)
        self.assertIn("560034", result)


class TestDataValidator(unittest.TestCase):
    """Test cases for DataValidator"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = DataValidator()
    
    def test_validate_pincode_valid(self):
        """Test validation of valid pincode"""
        self.assertTrue(self.validator.validate_pincode("110001"))
        self.assertTrue(self.validator.validate_pincode("560034"))
        self.assertTrue(self.validator.validate_pincode("400058"))
    
    def test_validate_pincode_invalid(self):
        """Test validation of invalid pincode"""
        self.assertFalse(self.validator.validate_pincode("000000"))
        self.assertFalse(self.validator.validate_pincode("12345"))
        self.assertFalse(self.validator.validate_pincode("1234567"))
        self.assertFalse(self.validator.validate_pincode(""))
    
    def test_validate_income_valid(self):
        """Test validation of valid income"""
        self.assertTrue(self.validator.validate_income(50000))
        self.assertTrue(self.validator.validate_income(75000))
        self.assertTrue(self.validator.validate_income(120000))
    
    def test_validate_income_invalid(self):
        """Test validation of invalid income"""
        self.assertFalse(self.validator.validate_income(1000))  # Too low
        self.assertFalse(self.validator.validate_income(20000000))  # Too high
        self.assertFalse(self.validator.validate_income(None))
        self.assertFalse(self.validator.validate_income("invalid"))
    
    def test_validate_loan_type(self):
        """Test validation of loan types"""
        self.assertTrue(self.validator.validate_loan_type("Home Loan"))
        self.assertTrue(self.validator.validate_loan_type("Personal Loan"))
        self.assertTrue(self.validator.validate_loan_type("Vehicle Loan"))
        self.assertFalse(self.validator.validate_loan_type("Invalid Loan"))
        self.assertFalse(self.validator.validate_loan_type(""))
    
    def test_validate_income_source(self):
        """Test validation of income source"""
        self.assertTrue(self.validator.validate_income_source("Salaried"))
        self.assertTrue(self.validator.validate_income_source("Self-employed"))
        self.assertFalse(self.validator.validate_income_source("Other"))
        self.assertFalse(self.validator.validate_income_source(""))
    
    def test_confidence_score_complete(self):
        """Test confidence score calculation for complete data"""
        data = {
            'loan_type': 'Home Loan',
            'monthly_income': 75000,
            'source_of_income': 'Salaried',
            'address': 'B-42, Koramangala, Bangalore, 560034',
            'pincode': '560034'
        }
        score = self.validator.calculate_confidence_score(data)
        self.assertGreaterEqual(score, 0.9)
    
    def test_confidence_score_partial(self):
        """Test confidence score calculation for partial data"""
        data = {
            'loan_type': 'Home Loan',
            'monthly_income': 75000,
            'source_of_income': None,
            'address': 'Bangalore',
            'pincode': None
        }
        score = self.validator.calculate_confidence_score(data)
        self.assertLess(score, 0.7)


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = DataExtractor()
    
    def test_full_transcript_extraction(self):
        """Test extraction from a complete transcript"""
        transcript = """
        Agent: नमस्ते! मैं अरुण हूं ABC फाइनेंस से।
        Customer: हां बोलिए।
        Agent: आपको किस तरह का loan चाहिए?
        Customer: मुझे home loan चाहिए।
        Agent: आपकी monthly income कितनी है?
        Customer: 75 हजार per month।
        Agent: आपका employment status क्या है?
        Customer: मैं salaried employee हूं। मैं एक IT company में job करता हूं।
        Agent: आपका address?
        Customer: B-42, Koramangala, Bangalore, 560034।
        """
        
        result = self.extractor.extract_all(transcript)
        
        self.assertEqual(result['loan_type'], 'Home Loan')
        self.assertEqual(result['monthly_income'], 75000)
        self.assertEqual(result['source_of_income'], 'Salaried')
        self.assertIsNotNone(result['address'])
        self.assertEqual(result['pincode'], '560034')


if __name__ == '__main__':
    unittest.main()

