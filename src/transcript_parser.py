"""
Main Transcript Parser for Bolna.ai Voice AI Loan Lead Qualification

This module parses conversation transcripts from Bolna.ai and extracts
structured loan information into CSV format.
"""

import json
import csv
import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.extractor import DataExtractor
from src.utils.validator import DataValidator


class TranscriptParser:
    """
    Main parser class for processing Bolna.ai transcripts
    """
    
    def __init__(self, verbose: bool = False):
        """
        Initialize the transcript parser
        
        Args:
            verbose: Enable verbose logging
        """
        self.extractor = DataExtractor()
        self.validator = DataValidator()
        self.verbose = verbose
        self.raw_json = None  # Store raw JSON for structured extraction
        
        # Setup logging
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def load_transcript_json(self, file_path: str) -> str:
        """
        Load transcript from Bolna JSON format
        
        Args:
            file_path: Path to JSON transcript file
            
        Returns:
            Transcript text string
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Store raw JSON for smart extraction
            self.raw_json = data
            
            # Handle different Bolna JSON formats
            transcript_text = ""
            
            # Format 1: Direct transcript field
            if 'transcript' in data:
                transcript_text = data['transcript']
            
            # Format 2: Messages array
            elif 'messages' in data:
                messages = data['messages']
                transcript_parts = []
                for msg in messages:
                    speaker = msg.get('speaker', msg.get('role', 'unknown'))
                    text = msg.get('text', msg.get('content', ''))
                    transcript_parts.append(f"{speaker}: {text}")
                transcript_text = "\n".join(transcript_parts)
            
            # Format 3: Conversation array
            elif 'conversation' in data:
                conversation = data['conversation']
                transcript_parts = []
                for turn in conversation:
                    speaker = turn.get('speaker', 'unknown')
                    text = turn.get('text', '')
                    transcript_parts.append(f"{speaker}: {text}")
                transcript_text = "\n".join(transcript_parts)
            
            # Format 4: Direct text
            elif isinstance(data, str):
                transcript_text = data
            
            # Format 5: Entire JSON as string
            else:
                transcript_text = json.dumps(data)
            
            self.logger.debug(f"Loaded transcript from JSON: {len(transcript_text)} characters")
            return transcript_text
            
        except Exception as e:
            self.logger.error(f"Error loading JSON transcript: {e}")
            raise
    
    def load_transcript_text(self, file_path: str) -> str:
        """
        Load transcript from plain text file
        
        Args:
            file_path: Path to text transcript file
            
        Returns:
            Transcript text string
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                transcript_text = f.read()
            
            self.logger.debug(f"Loaded transcript from text: {len(transcript_text)} characters")
            return transcript_text
            
        except Exception as e:
            self.logger.error(f"Error loading text transcript: {e}")
            raise
    
    def parse_transcript(self, file_path: str, format_type: str = 'auto') -> Dict[str, Any]:
        """
        Parse a transcript file and extract loan information
        
        Args:
            file_path: Path to transcript file
            format_type: Format type ('json', 'text', or 'auto')
            
        Returns:
            Dictionary with extracted loan information
        """
        self.logger.info(f"Processing transcript: {file_path}")
        
        # Reset state for new file
        self.raw_json = None
        self.extractor.set_conversation_data(None)
        
        # Load transcript based on format
        if format_type == 'auto':
            # Auto-detect format from file extension
            if file_path.endswith('.json'):
                transcript_text = self.load_transcript_json(file_path)
            else:
                transcript_text = self.load_transcript_text(file_path)
        elif format_type == 'json':
            transcript_text = self.load_transcript_json(file_path)
        else:
            transcript_text = self.load_transcript_text(file_path)
        
        # Pass structured conversation data to extractor if available
        if self.raw_json:
            conversation = None
            
            # Check if raw_json is a list (flat array format like Bolna.ai)
            if isinstance(self.raw_json, list):
                conversation = self.raw_json
            # Check for nested conversation/messages keys
            elif isinstance(self.raw_json, dict):
                if 'conversation' in self.raw_json:
                    conversation = self.raw_json['conversation']
                elif 'messages' in self.raw_json:
                    conversation = self.raw_json['messages']
            
            if conversation:
                self.extractor.set_conversation_data(conversation)
        
        # Extract data
        extracted_data = self.extractor.extract_all(transcript_text)
        
        # Validate and calculate confidence
        all_valid, field_validations, confidence_score = self.validator.validate_all(extracted_data)
        
        # Log results
        if self.verbose:
            self.logger.debug(f"Extracted data: {extracted_data}")
            self.logger.debug(f"Field validations: {field_validations}")
        
        self.logger.info(f"Extraction complete. Confidence: {confidence_score}")
        
        # Prepare result
        result = {
            'loan_type': extracted_data.get('loan_type', ''),
            'monthly_income': extracted_data.get('monthly_income', ''),
            'source_of_income': extracted_data.get('source_of_income', ''),
            'address': extracted_data.get('address', ''),
            'confidence_score': confidence_score,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'source_file': Path(file_path).name
        }
        
        # Log warnings for missing data
        for field in ['loan_type', 'monthly_income', 'source_of_income', 'address']:
            if not result[field]:
                self.logger.warning(f"Could not extract: {field}")
        
        return result
    
    def parse_multiple_transcripts(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Parse all transcripts in a directory
        
        Args:
            directory_path: Path to directory containing transcripts
            
        Returns:
            List of dictionaries with extracted data
        """
        results = []
        directory = Path(directory_path)
        
        # Find all transcript files
        transcript_files = list(directory.glob('*.json')) + list(directory.glob('*.txt'))
        
        self.logger.info(f"Found {len(transcript_files)} transcript files")
        
        for file_path in transcript_files:
            try:
                result = self.parse_transcript(str(file_path))
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error processing {file_path}: {e}")
        
        return results
    
    def export_to_csv(self, data: List[Dict[str, Any]], output_path: str):
        """
        Export extracted data to CSV file
        
        Args:
            data: List of dictionaries with extracted data
            output_path: Path to output CSV file
        """
        if not data:
            self.logger.warning("No data to export")
            return
        
        # Define CSV columns
        fieldnames = [
            'loan_type',
            'monthly_income',
            'source_of_income',
            'address',
            'confidence_score',
            'timestamp',
            'source_file'
        ]
        
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            self.logger.info(f"Successfully exported {len(data)} record(s) to {output_path}")
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {e}")
            raise


def main():
    """
    Main entry point for command-line usage
    """
    parser = argparse.ArgumentParser(
        description='Parse Bolna.ai transcripts and extract loan lead information',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Parse single JSON transcript
  python transcript_parser.py --input recording.json --output leads.csv
  
  # Parse text transcript with verbose output
  python transcript_parser.py --input transcript.txt --format text --output results.csv --verbose
  
  # Parse all transcripts in a directory
  python transcript_parser.py --input data/sample_transcripts/ --output all_leads.csv
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Input transcript file or directory'
    )
    
    parser.add_argument(
        '--output', '-o',
        required=True,
        help='Output CSV file path'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['json', 'text', 'auto'],
        default='auto',
        help='Input format (default: auto-detect)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Initialize parser
    transcript_parser = TranscriptParser(verbose=args.verbose)
    
    # Process input
    input_path = Path(args.input)
    
    if input_path.is_dir():
        # Process directory
        results = transcript_parser.parse_multiple_transcripts(str(input_path))
    elif input_path.is_file():
        # Process single file
        result = transcript_parser.parse_transcript(str(input_path), args.format)
        results = [result]
    else:
        print(f"Error: Input path '{args.input}' does not exist")
        sys.exit(1)
    
    # Export to CSV
    transcript_parser.export_to_csv(results, args.output)
    
    # Print summary
    print("\n" + "="*60)
    print("EXTRACTION SUMMARY")
    print("="*60)
    print(f"Total records processed: {len(results)}")
    print(f"Output file: {args.output}")
    
    if results:
        avg_confidence = sum(r['confidence_score'] for r in results) / len(results)
        print(f"Average confidence score: {avg_confidence:.2f}")
    
    print("="*60)


if __name__ == '__main__':
    main()

