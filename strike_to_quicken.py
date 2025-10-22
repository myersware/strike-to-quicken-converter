#!/usr/bin/env python3
"""
Strike to Quicken Investment Converter

Converts Strike transaction CSV files to Quicken investment import format.
"""

import csv
import argparse
import sys
from datetime import datetime
from pathlib import Path
try:
    import tkinter as tk
    from tkinter import filedialog
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False


class StrikeToQuickenConverter:
    """
    Converter for Strike transaction CSV to Quicken investment format.
    """

    # Quicken investment import format columns (matching InvestmentTransactionsSample.csv)
    QUICKEN_COLUMNS = [
        'action', 'date', 'account', 'security', 'optionalSymbol',
        'shares', 'price', 'amount', 'commissionFee', 'num',
        'payee', 'memo', 'clearedStatus', 'category', 'tag',
        'transferAccount', 'basisDate'
    ]

    # Mapping of Strike transaction types to Quicken actions
    ACTION_MAPPING = {
        'Deposit': 'MiscInc',  # Cash deposit
        'Purchase': 'Bought',  # Buying cryptocurrency
        'Send': 'Removed',  # Removing shares (sending cryptocurrency)
        # Legacy mappings for backward compatibility
        'BUY': 'Bought',
        'SELL': 'Sold',
        'DEPOSIT': 'MiscInc',
        'WITHDRAWAL': 'MiscExp',
        'DIVIDEND': 'Div',
        'INTEREST': 'IntInc',
    }

    def __init__(self):
        self.strike_columns = None

    def load_strike_csv(self, file_path):
        """
        Load and validate Strike CSV file.

        Args:
            file_path (str): Path to the Strike CSV file

        Returns:
            list: List of transaction dictionaries
        """
        try:
            transactions = []
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    transactions.append(row)

            print(f"Loaded {len(transactions)} transactions from {file_path}")
            if transactions:
                print(f"Columns found: {list(transactions[0].keys())}")
            return transactions
        except Exception as e:
            print(f"Error loading CSV file: {e}")
            sys.exit(1)

    def map_strike_to_quicken(self, strike_transactions):
        """
        Convert Strike transactions to Quicken format.

        Args:
            strike_transactions (list): List of Strike transaction dictionaries

        Returns:
            list: List of Quicken-formatted transaction dictionaries
        """
        quicken_transactions = []

        # Convert each transaction
        for transaction in strike_transactions:
            quicken_row = self._convert_transaction(transaction)
            quicken_transactions.append(quicken_row)

        return quicken_transactions

    def _convert_transaction(self, strike_row):
        """
        Convert a single Strike transaction to Quicken format.

        Args:
            strike_row (dict): Single transaction row from Strike CSV

        Returns:
            dict: Quicken-formatted transaction
        """
        # Extract and convert values, handling empty strings and None values
        def safe_float(value):
            try:
                return float(value) if value and str(value).strip() else 0.0
            except (ValueError, TypeError):
                return 0.0

        def safe_str(value):
            return str(value).strip() if value else ''

        # Map Strike fields to Quicken format (matching InvestmentTransactionsSample.csv)
        # Handle both old and new Strike CSV formats
        transaction_type = safe_str(strike_row.get('Transaction Type', strike_row.get('Type', '')))
        date_field = safe_str(strike_row.get('Date & Time (UTC)', strike_row.get('Date', '')))
        amount_usd = safe_float(strike_row.get('Amount USD', ''))
        amount_btc = safe_float(strike_row.get('Amount BTC', ''))
        btc_price = safe_float(strike_row.get('BTC Price', ''))
        fee_usd = safe_float(strike_row.get('Fee USD', ''))

        # Determine if this is a crypto transaction
        is_crypto_transaction = transaction_type in ['Purchase', 'Send']

        # Build memo with relevant information
        memo_parts = []
        reference = safe_str(strike_row.get('Reference', ''))
        if reference:
            memo_parts.append(f"Ref: {reference}")
        destination = safe_str(strike_row.get('Destination', ''))
        if destination:
            memo_parts.append(f"To: {destination}")
        description = safe_str(strike_row.get('Description', ''))
        if description:
            memo_parts.append(description)
        memo = ' | '.join(memo_parts) if memo_parts else transaction_type

        # For crypto transactions, use absolute values and handle missing data appropriately
        if is_crypto_transaction:
            # For Send transactions, we may not have USD amount or price
            final_amount = abs(amount_usd) if amount_usd != 0.0 else ''
            final_price = btc_price if btc_price != 0.0 else ''
        else:
            # For cash transactions (deposits), use the USD amount as-is
            final_amount = amount_usd
            final_price = 0.0

        transaction = {
            'action': self._map_action(transaction_type),
            'date': self._parse_date(date_field),
            'account': 'Strike',  # Account name for Strike
            'security': 'Bitcoin - USD' if is_crypto_transaction else '',
            'optionalSymbol': 'BTC' if is_crypto_transaction else '',
            'shares': abs(amount_btc) if is_crypto_transaction else 0.0,
            'price': final_price,
            'amount': final_amount,
            'commissionFee': fee_usd,
            'num': reference,  # Use reference as transaction number
            'payee': '',  # Payee name (optional)
            'memo': memo,
            'clearedStatus': 'c',  # Default to cleared status
            'category': '',  # Category (optional)
            'tag': '',  # Tag (optional)
            'transferAccount': '',  # Transfer account (optional)
            'basisDate': ''  # Basis date (optional)
        }

        return transaction

    def _parse_date(self, date_str):
        """
        Parse date string to Quicken format (YYYY-MM-DD).

        Args:
            date_str (str): Date string from Strike CSV

        Returns:
            str: Formatted date string
        """
        if not date_str:
            return ''

        try:
            # Try different date formats - adjust based on Strike format
            formats_to_try = [
                '%Y-%m-%d',           # 2024-01-15
                '%m/%d/%Y',           # 01/15/2024
                '%Y/%m/%d %H:%M:%S',  # 2024/01/15 14:30:00
                '%b %d %Y %H:%M:%S', # May 07 2025 04:34:25
            ]

            for fmt in formats_to_try:
                try:
                    date_obj = datetime.strptime(str(date_str), fmt)
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            return date_str  # Return as-is if can't parse
        except Exception:
            return date_str

    def _map_action(self, strike_action):
        """
        Map Strike action to Quicken action.

        Args:
            strike_action (str): Action from Strike CSV

        Returns:
            str: Quicken action
        """
        # Try exact match first, then uppercase match for backward compatibility
        if strike_action in self.ACTION_MAPPING:
            return self.ACTION_MAPPING[strike_action]
        return self.ACTION_MAPPING.get(str(strike_action).upper(), strike_action)

    def save_quicken_csv(self, quicken_transactions, output_path):
        """
        Save Quicken-formatted data to CSV.

        Args:
            quicken_transactions (list): List of Quicken-formatted transaction dictionaries
            output_path (str): Output file path

        Returns:
            bool: True if file was saved successfully, False if operation was cancelled
        """
        output_path_obj = Path(output_path)

        # Check if file exists and ask for confirmation before overwriting
        if output_path_obj.exists():
            try:
                response = input(f"Output file '{output_path}' already exists. Overwrite? (y/N): ").strip().lower()
                if response not in ['y', 'yes']:
                    print("Operation cancelled. File not overwritten.")
                    return False
            except (EOFError, KeyboardInterrupt):
                print("\nOperation cancelled.")
                return False

        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                if quicken_transactions:
                    writer = csv.DictWriter(csvfile, fieldnames=self.QUICKEN_COLUMNS)
                    writer.writeheader()
                    writer.writerows(quicken_transactions)

            print(f"Converted data saved to {output_path}")
            print(f"Total transactions: {len(quicken_transactions)}")
            return True
        except Exception as e:
            print(f"Error saving output file: {e}")
            sys.exit(1)


def select_input_file():
    """Show file browser dialog to select input file."""
    if not TKINTER_AVAILABLE:
        print("Error: tkinter is not available. Please provide input file as command line argument.")
        sys.exit(1)

    root = tk.Tk()
    root.withdraw()  # Hide the main window

    file_path = filedialog.askopenfilename(
        title="Select Strike CSV file",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
    )

    root.destroy()
    return file_path


def main():
    """Main function to run the converter."""
    parser = argparse.ArgumentParser(
        description='Convert Strike transaction CSV to Quicken investment format'
    )
    parser.add_argument(
        'input_file',
        nargs='?',  # Make input_file optional
        help='Path to Strike CSV file (if not provided, file browser will open)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: same directory as input file with "_quicken" suffix)'
    )

    args = parser.parse_args()

    # Get input file path
    input_file = args.input_file
    if not input_file:
        print("No input file specified. Opening file browser...")
        input_file = select_input_file()
        if not input_file:  # User cancelled
            print("No file selected. Exiting.")
            sys.exit(0)

    input_path = Path(input_file)

    # Check if input file exists
    if not input_path.exists():
        print(f"Error: Input file '{input_file}' does not exist")
        sys.exit(1)

    # Determine output file path
    if args.output:
        output_file = args.output
    else:
        # Default: same directory as input file, with "_quicken" suffix
        output_file = input_path.parent / f"{input_path.stem}_quicken.csv"

    # Initialize converter
    converter = StrikeToQuickenConverter()

    # Load Strike data
    strike_data = converter.load_strike_csv(str(input_path))

    # Convert to Quicken format
    quicken_data = converter.map_strike_to_quicken(strike_data)

    # Save output
    save_success = converter.save_quicken_csv(quicken_data, str(output_file))

    if save_success:
        print("\nConversion completed successfully!")
        print(f"Input: {input_path}")
        print(f"Output: {output_file}")
    else:
        print(f"\nConversion cancelled. Input file was processed but output was not saved.")
        print(f"Input: {input_path}")


if __name__ == '__main__':
    main()
