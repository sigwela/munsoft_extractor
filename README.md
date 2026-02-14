# Munsoft Extractor Library

A Python library for extracting and parsing Munsoft report documents into structured Pandas DataFrames.

## Installation

```
bash
# Clone or download this library to your project
from munsoft_extractor import munsoft_to_dataframe
```

## Quick Start

```
python
from munsoft_extractor import munsoft_to_dataframe

# Extract data from a Munsoft report
df = munsoft_to_dataframe("path/to/munsoft_report.txt")
print(df.head())
```

## Features

- **Easy to Use**: Simple one-line extraction from text file to DataFrame
- **Flexible**: Configurable patterns for different Munsoft document types
- **Robust**: Handles different encodings (UTF-8, Latin-1)
- **Extensible**: Custom column slices and parsing functions
- **Diagnostic Tools**: Built-in report structure analysis

## Usage Examples

### Basic Usage

```
python
from munsoft_extractor import munsoft_to_dataframe

# Extract from a single file
df = munsoft_to_dataframe("reports/consumer_report.txt")
print(df.head())
```

### Processing Multiple Files

```
python
from munsoft_extractor import process_multiple_files

# Process multiple files and combine into one DataFrame
df = process_multiple_files([
    "reports/report1.txt",
    "reports/report2.txt",
    "reports/report3.txt"
])
```

### Using Different Document Types

```
python
from munsoft_extractor import munsoft_to_dataframe
from munsoft_extractor.config import get_config

# Use pre-configured document type
config = get_config("consumer_report")

df = munsoft_to_dataframe(
    "path/to/report.txt",
    account_pattern=config["account_pattern"],
    remove_keywords=config["remove_keywords"],
    column_slices=config["column_slices"]
)
```

### Custom Configuration

```
python
from munsoft_extractor import munsoft_to_dataframe
from munsoft_extractor.config import create_custom_config, register_custom_config

# Create a custom configuration
custom_config = create_custom_config(
    name="my_custom_report",
    description="Custom Munsoft report format",
    account_pattern=r"^\d{9}\b",  # 9-digit accounts
    remove_keywords=["Custom Header", "Report Title"]
)

# Register and use it
register_custom_config({"my_custom_report": custom_config})
```

### Using Individual Pipeline Stages

```
python
from munsoft_extractor import (
    ingest_report,
    diagnose_report,
    clean_headers,
    extract_accounts,
    build_dataframe
)

# Manual pipeline control
lines = ingest_report("report.txt")
diagnose_report(lines)
clean = clean_headers(lines)
accounts = extract_accounts(clean)
df = build_dataframe(accounts)
```

### Using the Quick Extract Function

```
python
from munsoft_extractor import extract

# Shorthand for quick extraction
df = extract("path/to/report.txt")
```

## API Reference

### Main Functions

#### `munsoft_to_dataframe(file_path, **kwargs)`
Full pipeline to convert a Munsoft text report to a DataFrame.

**Parameters:**
- `file_path` (str): Path to the Munsoft report text file
- `run_diagnostics` (bool): Whether to run diagnostic analysis (default: True)
- `clean_df` (bool): Whether to apply additional DataFrame cleaning (default: True)
- `remove_keywords` (List[str]): Custom keywords to remove during header cleaning
- `account_pattern` (str): Custom regex pattern for account number detection
- `column_slices` (Dict): Custom column position tuples for parsing
- `normalize_categoricals` (bool): Whether to normalize categorical columns to Title Case (default: True)
- `verbose` (bool): Whether to print status messages (default: True)

**Returns:**
- `pd.DataFrame`: Clean DataFrame with parsed Munsoft data

#### `process_multiple_files(file_paths, combine=True, **kwargs)`
Process multiple Munsoft report files.

#### `extract(file_path, **kwargs)`
Quick extraction function - shorthand for `munsoft_to_dataframe`.

### Core Functions

- `ingest_report(file_path)` - Load raw Munsoft report from text file
- `diagnose_report(lines)` - Inspect Munsoft report structure
- `clean_headers(lines)` - Remove repeated headings and page headers
- `extract_accounts(clean_lines)` - Extract rows with valid account numbers
- `parse_account_row(line)` - Convert a row into a structured dictionary

### Parser Functions

- `build_dataframe(account_rows)` - Convert parsed rows into a DataFrame
- `clean_dataframe(df)` - Additional DataFrame cleaning utilities
- `get_summary_stats(df)` - Get summary statistics for a DataFrame

### Configuration Functions

- `get_config(document_type)` - Get pre-defined configuration for document types
- `create_custom_config(...)` - Create a custom configuration
- `register_custom_config(configs)` - Register custom configurations

## Document Types

The library supports multiple Munsoft document types:

- `consumer_report` - Standard Munsoft consumer/credit report (default)
- `business_report` - Munsoft business account report
- `property_report` - Munsoft property/erf report

## Requirements

- Python 3.7+
- pandas
- numpy (optional, for advanced features)

## License

MIT License

## Author

Munsoft Extractor Team
