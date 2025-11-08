"""
Data Extractor module for extracting loan information from Hindi/Hinglish transcripts
"""

import re
from typing import Dict, Optional, List, Tuple


class DataExtractor:
    """
    Extracts structured data from Hindi/Hinglish conversation transcripts
    """
    
    def __init__(self):
        """Initialize the data extractor with pattern definitions"""
        self._setup_patterns()
        self.conversation_data = None  # Will store structured conversation if available
    
    def _setup_patterns(self):
        """Setup regex patterns for data extraction"""
        
        # Loan type patterns - Hindi and English keywords
        self.loan_patterns = {
            'home': [
                r'(?:घर|home|house|housing|ghar)\s*(?:का|के लिए|लोन|loan)',
                r'(?:home\s*loan|housing\s*loan|ghar\s*ka\s*loan)',
            ],
            'personal': [
                r'(?:पर्सनल|personal|व्यक्तिगत)\s*(?:loan|लोन)',
                r'(?:personal\s*loan)',
            ],
            'vehicle': [
                r'(?:गाड़ी|car|vehicle|वाहन|bike|motor)\s*(?:का|के लिए|लोन|loan)',
                r'(?:vehicle\s*loan|car\s*loan|auto\s*loan)',
            ]
        }
        
        # Income patterns - various ways to express monthly income
        self.income_patterns = [
            r'(?:मासिक आय|monthly income|महीने में|per month)\s*(?:है|is|:)?\s*(?:₹|rs\.?|rupees?)?\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:₹|rs|rupees|रुपये|हजार|thousand|लाख|lakh|k)?',
            r'(?:कमाते हैं|कमाती हूं|earn|salary)\s*(?:है|is|:)?\s*(?:₹|rs\.?|rupees?)?\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:₹|rs|rupees|रुपये|हजार|thousand|लाख|lakh|k)?',
            # Pattern for "महीने में करीब 45000 कमाती हूं" (number before कमाती)
            r'(?:महीने में|per month)\s*(?:करीब|लगभग|around|approximately)?\s*(\d+(?:,\d+)*)\s*(?:कमाते|कमाती)',
            r'(?:₹|rs\.?|rupees?)\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:per month|monthly|महीने|महीना|मासिक)',
            r'(\d+(?:,\d+)*)\s*(?:हजार|thousand|k)\s*(?:monthly|per month|महीने)',
            r'(\d+(?:\.\d+)?)\s*(?:लाख|lakh|lakhs)\s*(?:monthly|per month|महीने)',
        ]
        
        # Income source patterns
        self.income_source_patterns = {
            'salaried': [
                r'\b(?:salaried|salary|salari|नौकरी|job|employed|employee|job\s*holder)\b',
                r'\b(?:company\s*में|work\s*in|working\s*in)\b',
                r'\bsalary\s*(?:दूं|देता|लेता|पाता)\b',  # Hindi patterns with "salary"
            ],
            'self_employed': [
                r'\b(?:self[- ]?employed|self\s*employee|business|व्यापार|खुद का|own\s*business)\b',
                r'\b(?:businessman|trader|entrepreneur|freelancer)\b',
            ]
        }
        
        # Address and pincode patterns
        self.pincode_pattern = r'\b([1-9]\d{5})\b'  # Indian pincode format
        self.address_pattern = r'(?:address|पता|रहता|live|stay)\s*(?:है|is|at|:)?\s*(.+?)(?:pincode|pin|है|।|$)'
    
    def extract_loan_type(self, text: str) -> Optional[str]:
        """
        Extract loan type from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            Loan type (Home Loan, Personal Loan, Vehicle Loan) or None
        """
        text_lower = text.lower()
        
        for loan_type, patterns in self.loan_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    return f"{loan_type.capitalize()} Loan"
        
        return None
    
    def extract_monthly_income(self, text: str) -> Optional[int]:
        """
        Extract monthly income from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            Monthly income as integer or None
        """
        text_lower = text.lower()
        
        # First, try to convert English number words to digits
        # Handle patterns like "fifty thousand", "twenty five thousand"
        word_to_num = {
            'ten': 10, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
            'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90,
            'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9
        }
        
        # Pattern for "fifty thousand", "twenty five thousand", etc.
        word_income_pattern = r'\b(ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:\s+(one|two|three|four|five|six|seven|eight|nine))?\s+thousand\b'
        word_match = re.search(word_income_pattern, text_lower)
        if word_match:
            tens = word_to_num.get(word_match.group(1), 0)
            ones = word_to_num.get(word_match.group(2), 0) if word_match.group(2) else 0
            amount = (tens + ones) * 1000
            if 5000 <= amount <= 10000000:
                return int(amount)
        
        # Pattern for "one lakh", "two lakh", etc.
        word_lakh_pattern = r'\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:lakh|lakhs)\b'
        lakh_match = re.search(word_lakh_pattern, text_lower)
        if lakh_match:
            num = word_to_num.get(lakh_match.group(1), 1)
            amount = num * 100000
            if 5000 <= amount <= 10000000:
                return int(amount)
        
        # Original numeric pattern matching
        for pattern in self.income_patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                try:
                    # Extract the number
                    amount_str = match.group(1)
                    amount_str = amount_str.replace(',', '')
                    amount = float(amount_str)
                    
                    # Check for multipliers (thousand, lakh, k)
                    context = match.group(0).lower()
                    
                    if any(word in context for word in ['लाख', 'lakh', 'lakhs']):
                        amount = amount * 100000
                    elif any(word in context for word in ['हजार', 'thousand', 'k']):
                        amount = amount * 1000
                    
                    # Validate reasonable income range (₹5,000 to ₹10,00,000 per month)
                    if 5000 <= amount <= 10000000:
                        return int(amount)
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def extract_income_source(self, text: str) -> Optional[str]:
        """
        Extract income source (Salaried/Self-employed) from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            Income source ("Salaried" or "Self-employed") or None
        """
        # If we have structured conversation data, use user responses only
        if self.conversation_data:
            user_responses = self.get_user_responses()
            user_text = " ".join(user_responses).lower()
            
            # Check for salaried first (give priority to direct "salary" mentions)
            # This handles "मैं salary दूं", "मैं salaried हूं", etc.
            for pattern in self.income_source_patterns['salaried']:
                if re.search(pattern, user_text, re.IGNORECASE):
                    return "Salaried"
            
            # Then check self-employed (only if salaried not found)
            for pattern in self.income_source_patterns['self_employed']:
                if re.search(pattern, user_text, re.IGNORECASE):
                    return "Self-employed"
            
            return None
        
        # Fall back to full text search
        text_lower = text.lower()
        
        # Check for self-employed keywords first (more specific)
        for pattern in self.income_source_patterns['self_employed']:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return "Self-employed"
        
        # Check for salaried keywords
        for pattern in self.income_source_patterns['salaried']:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return "Salaried"
        
        return None
    
    def extract_pincode(self, text: str) -> Optional[str]:
        """
        Extract pincode from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            6-digit pincode or None
        """
        # First try direct number pattern
        matches = re.findall(self.pincode_pattern, text)
        
        if matches:
            # Return the last mentioned pincode (usually most relevant)
            return matches[-1]
        
        # Try to extract from spoken format: "double one double zero one seven" = 110017
        # This handles cases where people speak out the pincode
        text_lower = text.lower()
        
        # Common patterns: "double X" means XX
        spoken_pattern = r'(?:pin\s*code|pincode)?\s*double\s+(\w+)\s+double\s+(\w+)\s+(\w+)\s+(\w+)'
        spoken_match = re.search(spoken_pattern, text_lower)
        
        if spoken_match:
            digit_words = {'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4',
                          'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9'}
            
            # Extract the groups
            d1 = digit_words.get(spoken_match.group(1), spoken_match.group(1))
            d2 = digit_words.get(spoken_match.group(2), spoken_match.group(2))
            d3 = digit_words.get(spoken_match.group(3), spoken_match.group(3))
            d4 = digit_words.get(spoken_match.group(4), spoken_match.group(4))
            
            # "double one" = "11", "double zero" = "00"
            pincode = f"{d1}{d1}{d2}{d2}{d3}{d4}"
            
            # Validate it's 6 digits and starts with 1-9
            if len(pincode) == 6 and pincode[0] != '0':
                return pincode
        
        return None
    
    def _extract_address_from_text(self, text: str, pincode: str) -> Optional[str]:
        """
        Helper method to extract clean address from a text segment containing pincode
        
        Args:
            text: Text segment containing address
            pincode: The pincode to use as anchor
            
        Returns:
            Cleaned address string or None
        """
        # First, extract just the address portion by finding text around pincode
        if pincode not in text:
            return None
        
        # Get text before and including pincode
        pincode_idx = text.find(pincode)
        text_before = text[:pincode_idx + 6]
        
        # Strategy 1: Look for where the address content actually starts
        best_addr = text_before
        
        # Pattern 1: "मेरा address है X" - start from X
        addr_pattern = re.search(r'(?:मेरा|मेरी)?\s*(?:address|पता)\s+(?:है|:)?\s+', text_before, re.IGNORECASE)
        if addr_pattern:
            best_addr = text_before[addr_pattern.end():]
        
        # Pattern 2: "मैं X में रहता हूं" - extract X and everything after
        # This pattern captures: "मुंबई में रहती हूं। Andheri West..."
        # Use [^\s]+ instead of \w to properly match Hindi characters
        city_pattern = re.search(r'(?:मैं|हम)\s+([^\s]+(?:\s+[^\s]+)*?)\s+(?:में|mein)\s+(?:रहता|रहती)\s+(?:हूं|हैं)', text_before, re.IGNORECASE | re.UNICODE)
        if city_pattern:
            # Get the city name
            city_name = city_pattern.group(1).strip()
            # Get everything after "रहता/रहती हूं"
            after_pattern = text_before[city_pattern.end():]
            # Clean up the "after" part (remove leading punctuation/whitespace)
            after_pattern = re.sub(r'^[।,.\s]+', '', after_pattern)
            # Remove "Pincode है/:" artifacts
            after_pattern = re.sub(r'[Pp]incode\s+(?:है|:)?\s*$', '', after_pattern).strip()
            
            # Combine: detailed address + city name (if we have detailed address)
            if after_pattern and len(after_pattern) > 5:
                # Format: "Andheri West, SV Road..., Mumbai, 400058"
                # Keep the address structure and add city
                best_addr = after_pattern
                # Add city if not already in address
                if city_name.lower() not in after_pattern.lower():
                    best_addr = f"{after_pattern}, {city_name}"
            else:
                # Just use city name
                best_addr = city_name + ", " + text_before[city_pattern.end():]
        
        # Strategy 2: If we still have a long string, try to find actual address components
        # Look for patterns like city names, plot numbers, building names, etc.
        if len(best_addr) > 100:  # Too long, likely has extra content
            # Try to find common address markers
            addr_markers = [
                r'(?:[Pp]lot|[Ff]lat|[Bb]uilding|[Ss]ector|[Bb]lock|[Rr]oad|[Bb]-\d+|[A-Z]-\d+)',
                r'(?:[Dd]elhi|[Mm]umbai|[Bb]angalore|[Bb]engaluru|[Pp]une|[Hh]yderabad|[Cc]hennai)'
            ]
            
            for marker_pattern in addr_markers:
                match = re.search(marker_pattern, best_addr)
                if match:
                    # Extract from this marker onwards
                    best_addr = best_addr[match.start():]
                    break
        
        # Clean up the extracted address
        addr = best_addr.strip()
        
        # Remove any remaining speaker/role prefixes that might have snuck in
        addr = re.sub(r'^.*?(?:agent|user|customer|caller)\s*:\s*', '', addr, flags=re.IGNORECASE)
        
        # Remove "मेरा address है" type prefixes
        addr = re.sub(r'^(?:मेरा|मेरी)?\s*(?:address|पता)\s+(?:है|:)?\s+', '', addr, flags=re.IGNORECASE)
        
        # Clean whitespace
        addr = re.sub(r'\s+', ' ', addr).strip()
        
        # Handle "Pincode है 560034" → just keep it for now
        addr = re.sub(r'[Pp]incode\s+(?:है|:)\s*', '', addr)
        
        # Clean leading punctuation
        addr = re.sub(r'^[।,.\s]+', '', addr)
        
        # If address contains "Agent:" or "Customer:", it means we got garbage - try to extract just the customer part
        if 'agent:' in addr.lower() or 'customer:' in addr.lower():
            # Try to find customer's response
            cust_match = re.search(r'[Cc]ustomer:\s*([^।\n]+?(?:' + pincode + r')[^।\n]*)', addr, re.IGNORECASE)
            if cust_match:
                addr = cust_match.group(1)
                addr = re.sub(r'\s+', ' ', addr).strip()
        
        # Ensure pincode is properly formatted at end
        if pincode in addr:
            # Remove everything after pincode
            pincode_idx = addr.find(pincode)
            addr = addr[:pincode_idx].strip('.,;: ।')
            
            # Remove any "Pincode है" artifacts at the end
            addr = re.sub(r',?\s*[Pp]incode\s*है?\s*$', '', addr).strip()
            addr = re.sub(r'।\s*$', '', addr).strip()
            
            # Format as: address, pincode
            addr = f"{addr}, {pincode}"
            
            # Final validation - must have reasonable length
            if len(addr) > 15:  # At least "City Name, 110001"
                return addr
        
        return None
    
    def extract_address(self, text: str) -> Optional[str]:
        """
        Extract complete address from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            Complete address string or None
        """
        # Find pincode first as anchor
        pincode = self.extract_pincode(text)
        
        if not pincode:
            return None
        
        # Convert to lowercase for matching
        text_lower = text.lower()
        
        # Strategy 1: Find address in user responses (looking for text between speakers or sentences)
        # Look for patterns like "मेरा address है ...", "मैं ... रहता हूं", etc.
        address_indicators = [
            r'(?:मेरा|मेरी)?\s*(?:address|पता)\s*(?:है|:)?\s*([^।\n]+?)\s*(?:pincode|pin)',
            r'(?:मैं|हम)\s+([^।\n]*?(?:में|mein|में)\s+रहता|रहती|rehta|live)\s*(?:हूं|हैं)',
            r'(?:रहता|रहती|live|stay)\s+(?:हूं|हैं|in)\s+([^।\n]+?)\s*(?:pincode|pin|\d{6})',
        ]
        
        for pattern in address_indicators:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                # Try to extract fuller context
                start_pos = max(0, match.start() - 50)
                end_pos = min(len(text), match.end() + 150)
                context = text[start_pos:end_pos]
                
                # Find the section with the pincode
                if pincode in context:
                    # Extract everything from address start to pincode
                    pincode_idx = context.find(pincode)
                    address_section = context[:pincode_idx + 6]
                    
                    # Clean up
                    address_section = re.sub(r'^.*?(?:address|पता|रहता|रहती|live|stay)\s*(?:है|हूं|हैं|in|at|:)?\s*', '', address_section, flags=re.IGNORECASE)
                    address_section = re.sub(r'\s+', ' ', address_section).strip()
                    
                    # Remove trailing punctuation except the pincode
                    if pincode in address_section:
                        # Ensure address has pincode at end
                        parts = address_section.split(pincode)
                        address_clean = parts[0].strip('.,;: ')
                        address_section = f"{address_clean}, {pincode}"
                        
                    if len(address_section) > 15:
                        return address_section
        
        # Strategy 2: Find user's text that contains the pincode
        # Look for JSON format with speaker/user labels
        json_user_pattern = r'"(?:speaker|role)":\s*"(?:user|customer)"[^}]*?"(?:text|content)":\s*"([^"]*?' + pincode + r'[^"]*?)"'
        match = re.search(json_user_pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            user_text = match.group(1).strip()
            # Extract the address part
            addr = self._extract_address_from_text(user_text, pincode)
            if addr:
                return addr
        
        # Look for plain text format (speaker: text)
        user_text_pattern = r'(?:user|customer):\s*([^a][^g][^e][^n][^t][^\n]{20,200}?' + pincode + r'[^\n]*)'
        matches = re.findall(user_text_pattern, text, re.IGNORECASE)
        for match in matches:
            if len(match) > 20:  # Ensure substantial content
                addr = self._extract_address_from_text(match, pincode)
                if addr:
                    return addr
        
        # Strategy 3: Simple context extraction around pincode
        pincode_idx = text.find(pincode)
        if pincode_idx > 20:
            # Get 150 chars before pincode
            start_idx = max(0, pincode_idx - 150)
            context = text[start_idx:pincode_idx + 6]
            
            # Try to find start of address (look for common markers)
            markers = ['address', 'पता', 'मैं', 'रहता', 'रहती', 'live', 'stay']
            best_start = 0
            for marker in markers:
                marker_idx = context.lower().rfind(marker)
                if marker_idx > best_start:
                    best_start = marker_idx
            
            if best_start > 0:
                address = context[best_start:]
                # Clean up
                address = re.sub(r'^.*?(?:address|पता|है|:)\s*', '', address, flags=re.IGNORECASE)
                address = re.sub(r'^.*?(?:रहता|रहती)\s+(?:हूं|हैं)\s*', '', address, flags=re.IGNORECASE)
                address = re.sub(r'\s+', ' ', address).strip()
                
                # Format with pincode
                if pincode in address and len(address) > 15:
                    if not address.endswith(pincode):
                        parts = address.split(pincode)
                        address = f"{parts[0].strip('.,;: ')}, {pincode}"
                    return address
        
        return None
    
    def set_conversation_data(self, conversation_data: Optional[List[Dict]]):
        """
        Set structured conversation data for smart extraction
        
        Args:
            conversation_data: List of conversation turns with speaker and text
        """
        self.conversation_data = conversation_data
    
    def get_user_responses(self) -> List[str]:
        """
        Get all user responses from structured conversation data
        
        Returns:
            List of user response texts
        """
        if not self.conversation_data:
            return []
        
        responses = []
        for turn in self.conversation_data:
            # Check for Bolna.ai JSON format: component="transcriber" + type="response"
            component = turn.get('component', '').lower()
            turn_type = turn.get('type', '').lower()
            
            # Bolna format: transcriber responses are user utterances
            if component == 'transcriber' and turn_type == 'response':
                text = turn.get('data', '')
                if text:
                    responses.append(text)
            # Standard format: speaker/role fields
            else:
                speaker = turn.get('speaker', turn.get('role', '')).lower()
                if speaker in ['user', 'customer', 'caller']:
                    text = turn.get('text', turn.get('content', ''))
                    if text:
                        responses.append(text)
        
        return responses
    
    def extract_address_from_conversation(self) -> Optional[str]:
        """
        Extract address directly from structured conversation data
        
        Returns:
            Clean address string or None
        """
        if not self.conversation_data:
            return None
        
        pincode = self.extract_pincode_from_conversation()
        if not pincode:
            return None
        
        # Find user responses
        user_responses = self.get_user_responses()
        
        # Strategy 1: Find response containing the pincode
        for response in user_responses:
            if pincode in response or 'double' in response.lower():
                addr = self._extract_address_from_text(response, pincode)
                if addr:
                    return addr
        
        # Strategy 2: Combine city/location from one response with pincode from another
        # Look for responses with "रहता/रहती हूं" or "live/stay" (location mention)
        location_text = None
        for response in user_responses:
            if re.search(r'(?:रहता|रहती|live|stay)\s+(?:हूं|हैं|in)', response, re.IGNORECASE):
                # Extract city/area name - improved pattern
                # Pattern 1: "मैं दिल्ली में रहता हूं" -> extract "दिल्ली"
                city_match = re.search(r'(?:मैं|main|हम)?\s*([^\s]+)\s+(?:में|mein)\s+(?:रहता|रहती)', response, re.IGNORECASE)
                if city_match:
                    location_text = city_match.group(1).strip()
                    break
                
                # Pattern 2: Try alternative - look for any word before में
                alt_match = re.search(r'([^\s]+)\s+में', response, re.IGNORECASE)
                if alt_match:
                    location_text = alt_match.group(1).strip()
                    break
        
        # If we found a location and have pincode, combine them
        if location_text and pincode:
            # Clean up location text (remove common prefixes)
            location_text = re.sub(r'^(?:मैं|main|हम)\s+', '', location_text, flags=re.IGNORECASE)
            return f"{location_text}, {pincode}"
        
        return None
    
    def extract_pincode_from_conversation(self) -> Optional[str]:
        """
        Extract pincode from structured conversation data
        
        Returns:
            Pincode string or None
        """
        if not self.conversation_data:
            return None
        
        # Check user responses for pincode
        user_responses = self.get_user_responses()
        for response in user_responses:
            matches = re.findall(self.pincode_pattern, response)
            if matches:
                return matches[-1]
        
        return None
    
    def extract_all(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extract all relevant information from transcript
        
        Args:
            text: Conversation transcript text
            
        Returns:
            Dictionary with all extracted fields
        """
        # Try structured extraction first if conversation data is available
        address = None
        pincode = None
        
        if self.conversation_data:
            address = self.extract_address_from_conversation()
            pincode = self.extract_pincode_from_conversation()
        
        # Fall back to text-based extraction if structured extraction didn't work
        if not address:
            address = self.extract_address(text)
        if not pincode:
            pincode = self.extract_pincode(text)
        
        return {
            'loan_type': self.extract_loan_type(text),
            'monthly_income': self.extract_monthly_income(text),
            'source_of_income': self.extract_income_source(text),
            'address': address,
            'pincode': pincode
        }

