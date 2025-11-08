"""
Demo Script for Voice AI Loan Lead Qualification Parser
Showcases the parser capabilities with a nice presentation
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.transcript_parser import TranscriptParser
from collections import Counter


def print_header():
    """Print a nice header"""
    print("\n" + "=" * 80)
    print(" " * 15 + "VOICE AI LOAN LEAD QUALIFICATION DEMO")
    print("=" * 80)


def print_section(title):
    """Print section header"""
    print("\n" + "-" * 80)
    print(f"  {title}")
    print("-" * 80)


def demo():
    """Run the demo"""
    print_header()
    
    print("\n[INFO] This demo showcases:")
    print("   * Intelligent transcript parsing from Bolna.ai")
    print("   * Multi-language support (Hindi/Hinglish)")
    print("   * Robust data extraction using NLP patterns")
    print("   * Structured CSV output for CRM integration")
    
    # Initialize parser
    print_section("[1] Initializing Parser")
    parser = TranscriptParser(verbose=False)
    print("[OK] Parser initialized successfully")
    
    # Process sample transcripts
    print_section("[2] Processing Sample Transcripts")
    
    sample_dir = Path("data/sample_transcripts")
    output_file = Path("data/output/demo_results.csv")
    
    if not sample_dir.exists():
        print("[ERROR] Sample transcripts directory not found!")
        return
    
    transcript_files = list(sample_dir.glob("*.json")) + list(sample_dir.glob("*.txt"))
    print(f"Found {len(transcript_files)} transcript files\n")
    
    results = []
    for i, file_path in enumerate(transcript_files, 1):
        print(f"{i}. Processing: {file_path.name}")
        try:
            result = parser.parse_transcript(str(file_path))
            results.append(result)
            
            # Show extracted info
            print(f"   [OK] Loan Type: {result['loan_type']}")
            if result['monthly_income']:
                print(f"   [OK] Monthly Income: Rs.{result['monthly_income']:,}")
            else:
                print(f"   [WARNING] Monthly Income: Not extracted")
            print(f"   [OK] Income Source: {result['source_of_income']}")
            print(f"   [OK] Confidence: {result['confidence_score']:.0%}\n")
        except Exception as e:
            print(f"   [ERROR] Error: {e}\n")
    
    # Export to CSV
    print_section("[3] Exporting Results")
    parser.export_to_csv(results, str(output_file))
    print(f"[OK] Results exported to: {output_file}")
    
    # Show summary statistics
    print_section("[4] Summary Statistics")
    
    print(f"\n[STATS] Total Leads Processed: {len(results)}")
    
    # Calculate average confidence
    avg_confidence = sum(r['confidence_score'] for r in results) / len(results) if results else 0
    print(f"[STATS] Average Confidence Score: {avg_confidence:.1%}")
    
    # Count complete data
    complete_count = sum(1 for r in results if r['confidence_score'] == 1.0)
    print(f"[STATS] Complete Data (100% confidence): {complete_count}/{len(results)}")
    
    # Loan type distribution
    loan_types = Counter(r['loan_type'] for r in results if r['loan_type'])
    print("\n[STATS] Loan Type Distribution:")
    for loan_type, count in loan_types.items():
        print(f"   * {loan_type}: {count}")
    
    # Average income
    incomes = [r['monthly_income'] for r in results if r['monthly_income']]
    if incomes:
        avg_income = sum(incomes) / len(incomes)
        print(f"\n[STATS] Average Monthly Income: Rs.{avg_income:,.0f}")
    
    # Income source distribution
    sources = Counter(r['source_of_income'] for r in results if r['source_of_income'])
    print("\n[STATS] Income Source Distribution:")
    for source, count in sources.items():
        print(f"   * {source}: {count}")
    
    # Final message
    print_section("[5] Demo Complete")
    print("\n[SUCCESS] The parser successfully extracted loan qualification data from conversations!")
    print(f"[INFO] Check the output file: {output_file}")
    print("\n[NEXT STEPS]")
    print("   1. Test with your own Bolna.ai recordings")
    print("   2. Integrate with your CRM system")
    print("   3. Customize extraction patterns for your needs")
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    try:
        demo()
    except KeyboardInterrupt:
        print("\n\n[ERROR] Demo interrupted by user")
    except Exception as e:
        print(f"\n\n[ERROR] Error running demo: {e}")
        import traceback
        traceback.print_exc()

