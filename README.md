# Strike to Quicken Investment Converter

A Python tool to convert Strike transaction CSV files to Quicken investment import format.

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage (with File Browser)
```bash
python strike_to_quicken.py
```
This will open a file browser dialog to select your Strike CSV file. The output will be saved in the same directory as the input file with a "_quicken" suffix.

### Specify Input File Directly
```bash
python strike_to_quicken.py your_strike_transactions.csv
```

### Specify Both Input and Output Files
```bash
python strike_to_quicken.py your_strike_transactions.csv -o my_quicken_import.csv
```

### File Browser Behavior
- If no input file is specified, a file browser dialog will open
- The dialog filters for CSV files by default but allows selection of all file types
- Output files are saved in the same directory as the input file by default
- Default output filename: `{input_filename}_quicken.csv`

### Overwrite Protection
- If the output file already exists, you will be prompted to confirm before overwriting
- Type `y` or `yes` to overwrite, or any other input to cancel
- This prevents accidental loss of existing data

## Strike CSV Format

The converter expects a Strike CSV with the following columns (as exported from Strike):
- Reference: Transaction reference ID
- Date & Time (UTC): Transaction date and time (format: "May 07 2025 04:34:25")
- Transaction Type: Type of transaction ("Deposit", "Purchase", "Send")
- Amount USD: USD amount (positive for deposits, negative for purchases)
- Fee USD: USD transaction fee
- Amount BTC: BTC amount (positive for receives, negative for purchases/sends)
- Fee BTC: BTC transaction fee (usually empty)
- BTC Price: BTC price at time of transaction
- Cost Basis (USD): USD cost basis
- Destination: Destination address for sends
- Description: Transaction description (usually empty)
- Note: Transaction note (usually empty)

## Transaction Type Mappings

Strike transaction types are mapped to Quicken actions as follows:
- **Deposit** → **MiscInc** (cash deposit)
- **Purchase** → **Bought** (buying cryptocurrency)
- **Send** → **Removed** (removing/sending shares)

## Quicken Investment Import Format

The output CSV will contain these columns in the standard Quicken investment import format (matching InvestmentTransactionsSample.csv):
- action: Transaction action (Bought, Sold, Removed, MiscInc, etc.)
- date: Transaction date (YYYY-MM-DD)
- account: Account name
- security: Security name
- optionalSymbol: Alternative security symbol
- shares: Number of shares
- price: Price per share
- amount: Total transaction amount
- commissionFee: Commission and fees
- num: Transaction number (optional)
- payee: Payee name (optional)
- memo: Transaction description
- clearedStatus: Cleared status (c = cleared)
- category: Transaction category (optional)
- tag: Transaction tag (optional)
- transferAccount: Transfer account (optional)
- basisDate: Cost basis date (optional)

## Customization

The converter includes placeholder mappings that may need to be adjusted based on your specific Strike CSV format. You may need to modify:

1. Date parsing formats in `_parse_date()`
2. Column mappings in `_convert_transaction()`
3. Action mappings in `ACTION_MAPPING`

## Sample Data

See the `sample_data/` directory for example CSV files.

## Requirements

- Python 3.7+
- pandas
- python-dateutil
