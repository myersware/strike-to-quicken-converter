#!/usr/bin/env python3
"""
Test script for the Strike to Quicken converter.
"""

import sys
from pathlib import Path
from strike_to_quicken import StrikeToQuickenConverter

def test_converter():
    """Test the converter with sample data."""
    print("Testing Strike to Quicken Converter...")

    # Path to sample data
    sample_input = Path("sample_data/sample_strike.csv")
    expected_output = Path("sample_data/sample_quicken_output.csv")
    test_output = Path("test_output.csv")

    if not sample_input.exists():
        print(f"Error: Sample input file {sample_input} not found")
        return False

    try:
        # Initialize converter
        converter = StrikeToQuickenConverter()

        # Load sample data
        strike_transactions = converter.load_strike_csv(str(sample_input))

        # Convert to Quicken format
        quicken_transactions = converter.map_strike_to_quicken(strike_transactions)

        # Save test output
        converter.save_quicken_csv(quicken_transactions, str(test_output))

        print(f"\nTest completed successfully!")
        print(f"Sample input: {sample_input}")
        print(f"Test output: {test_output}")
        print(f"Expected output: {expected_output}")

        # Basic validation
        if len(quicken_transactions) == len(strike_transactions):
            print(f"✓ Converted {len(quicken_transactions)} transactions successfully")
            return True
        else:
            print(f"✗ Transaction count mismatch: {len(quicken_transactions)} vs {len(strike_transactions)}")
            return False

    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_converter()
    sys.exit(0 if success else 1)
