"""
Data Validator module for validating extracted loan information
"""

import re
from typing import Dict, Any, Tuple


class DataValidator:
    """
    Validates extracted data and calculates confidence scores
    """
    
    @staticmethod
    def validate_pincode(pincode: str) -> bool:
        """
        Validate Indian pincode format
        
        Args:
            pincode: Pincode string to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not pincode:
            return False
        
        # Indian pincode: 6 digits, first digit 1-9
        pattern = r'^[1-9]\d{5}$'
        return bool(re.match(pattern, str(pincode)))
    
    @staticmethod
    def validate_income(income: Any) -> bool:
        """
        Validate monthly income value
        
        Args:
            income: Income value to validate
            
        Returns:
            True if valid, False otherwise
        """
        if income is None:
            return False
        
        try:
            income_val = int(income)
            # Reasonable monthly income range: ₹5,000 to ₹10,00,000
            return 5000 <= income_val <= 10000000
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_loan_type(loan_type: str) -> bool:
        """
        Validate loan type value
        
        Args:
            loan_type: Loan type string to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not loan_type:
            return False
        
        valid_types = ['Home Loan', 'Personal Loan', 'Vehicle Loan']
        return loan_type in valid_types
    
    @staticmethod
    def validate_income_source(source: str) -> bool:
        """
        Validate income source value
        
        Args:
            source: Income source string to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not source:
            return False
        
        valid_sources = ['Salaried', 'Self-employed']
        return source in valid_sources
    
    @staticmethod
    def validate_address(address: str) -> bool:
        """
        Validate address string
        
        Args:
            address: Address string to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not address:
            return False
        
        # Address should be at least 10 characters
        return len(str(address).strip()) >= 10
    
    @classmethod
    def calculate_confidence_score(cls, data: Dict[str, Any]) -> float:
        """
        Calculate confidence score based on data completeness and validity
        
        Args:
            data: Dictionary with extracted data
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        total_fields = 4  # loan_type, monthly_income, source_of_income, address
        valid_fields = 0
        
        # Check loan type
        if cls.validate_loan_type(data.get('loan_type')):
            valid_fields += 1
        
        # Check monthly income
        if cls.validate_income(data.get('monthly_income')):
            valid_fields += 1
        
        # Check income source
        if cls.validate_income_source(data.get('source_of_income')):
            valid_fields += 1
        
        # Check address (with bonus for valid pincode)
        address = data.get('address')
        if cls.validate_address(address):
            # Check if address contains a valid pincode
            pincode = data.get('pincode')
            if pincode and cls.validate_pincode(pincode) and pincode in str(address):
                valid_fields += 1.0  # Full credit for address with valid pincode
            else:
                valid_fields += 0.7  # Partial credit for address without pincode
        
        return round(valid_fields / total_fields, 2)
    
    @classmethod
    def validate_all(cls, data: Dict[str, Any]) -> Tuple[bool, Dict[str, bool], float]:
        """
        Validate all fields and return detailed results
        
        Args:
            data: Dictionary with extracted data
            
        Returns:
            Tuple of (all_valid, field_validation_dict, confidence_score)
        """
        validations = {
            'loan_type': cls.validate_loan_type(data.get('loan_type')),
            'monthly_income': cls.validate_income(data.get('monthly_income')),
            'source_of_income': cls.validate_income_source(data.get('source_of_income')),
            'address': cls.validate_address(data.get('address')),
            'pincode': cls.validate_pincode(data.get('pincode'))
        }
        
        confidence = cls.calculate_confidence_score(data)
        all_valid = all([validations[k] for k in ['loan_type', 'monthly_income', 'source_of_income', 'address']])
        
        return all_valid, validations, confidence

