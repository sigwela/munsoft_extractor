#!/usr/bin/env python
# coding: utf-8

"""
Parser module for Munsoft reports.
This module contains Stage 6 of the Munsoft pipeline - building DataFrames.
"""

import pandas as pd
from typing import List, Dict, Optional


def build_dataframe(
    account_rows: List[str],
    parse_function=None,
    normalize_categoricals: bool = True,
    verbose: bool = True
) -> pd.DataFrame:
    """
    Stage 6: Convert parsed account rows (strings) into
    a clean Pandas DataFrame using parse_account_row(),
    and normalise selected categorical columns to Title Case.
    
    Args:
        account_rows: List of raw account row strings.
        parse_function: Custom function to parse each row. 
                       If None, uses default parse_account_row from core.
        normalize_categoricals: Whether to normalize categorical columns to Title Case.
        verbose: Whether to print status messages.
        
    Returns:
        pd.DataFrame: Clean DataFrame with parsed Munsoft data.
    """
    # Import default parser if not provided
    if parse_function is None:
        from .core import parse_account_row
        parse_function = parse_account_row

    # Convert each raw line into a structured record
    records = [parse_function(row) for row in account_rows]

    # Build DataFrame
    df = pd.DataFrame(records)

    # --- Normalise categorical columns to 'Title Case' ---
    if normalize_categoricals:
        categorical_cols = ["CustomerName", "Status", "AccountType", "PrintAddress"]

        for col in categorical_cols:
            if col in df.columns:
                # Strip whitespace, lowercase, then Capitalise First Alphabet (Title Case)
                df[col] = (
                    df[col]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .str.title()
                )

    if verbose:
        print("DataFrame created successfully (categoricals normalised)")
        print(df.head())

    return df


def clean_dataframe(
    df: pd.DataFrame,
    remove_duplicates: bool = True,
    handle_missing: str = "drop",
    convert_dates: bool = True,
    date_columns: Optional[List[str]] = None,
    verbose: bool = True
) -> pd.DataFrame:
    """
    Additional DataFrame cleaning utilities for Munsoft data.
    
    Args:
        df: Input DataFrame.
        remove_duplicates: Whether to remove duplicate rows.
        handle_missing: How to handle missing values ('drop', 'fill', 'keep').
        convert_dates: Whether to convert date columns to datetime.
        date_columns: List of columns to convert to dates. If None, attempts to convert
                     'LastPaymentDate' and any column with 'Date' in the name.
        verbose: Whether to print status messages.
        
    Returns:
        pd.DataFrame: Cleaned DataFrame.
    """
    df = df.copy()
    
    # Remove duplicates
    if remove_duplicates:
        before = len(df)
        df = df.drop_duplicates()
        if verbose and len(df) != before:
            print(f"Removed {before - len(df)} duplicate rows")
    
    # Handle missing values
    if handle_missing == "drop":
        before = len(df)
        df = df.dropna()
        if verbose and len(df) != before:
            print(f"Dropped {before - len(df)} rows with missing values")
    elif handle_missing == "fill":
        df = df.fillna("")
        if verbose:
            print("Filled missing values with empty strings")
    
    # Convert date columns
    if convert_dates:
        if date_columns is None:
            # Auto-detect date columns
            date_columns = [col for col in df.columns if 'Date' in col]
        
        for col in date_columns:
            if col in df.columns:
                # First, replace empty strings and 'None' with NaN before converting
                df[col] = df[col].replace(['', 'None', 'nan', 'NaN'], pd.NA)
                
                # Only convert non-null values
                valid_mask = df[col].notna()
                if valid_mask.any():
                    try:
                        # Try multiple date formats
                        for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d']:
                            try:
                                # Only convert valid values
                                df.loc[valid_mask, col] = pd.to_datetime(df.loc[valid_mask, col], format=fmt)
                                if verbose:
                                    print(f"Converted '{col}' to datetime using format {fmt}")
                                break
                            except ValueError:
                                continue
                        else:
                            # If no format works, try pandas automatic parsing for valid values only
                            df.loc[valid_mask, col] = pd.to_datetime(df.loc[valid_mask, col], dayfirst=True, errors='coerce')
                            if verbose:
                                print(f"Converted '{col}' to datetime (auto-detected format)")
                    except Exception as e:
                        if verbose:
                            print(f"Warning: Could not convert '{col}' to datetime: {e}")
    
    # Clean numeric columns
    numeric_cols = ['OutstandingBalance', 'LastPayment']
    for col in numeric_cols:
        if col in df.columns:
            # Remove currency symbols, commas, and convert to numeric
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(',', '', regex=False)
                .str.replace('$', '', regex=False)
                .str.replace('R', '', regex=False)
                .str.strip()
            )
            # Try to convert to numeric, coercing errors to NaN
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    if verbose:
        print(f"DataFrame cleaning complete. Final shape: {df.shape}")
    
    return df


def get_summary_stats(df: pd.DataFrame) -> Dict:
    """
    Get summary statistics for a Munsoft DataFrame.
    
    Args:
        df: Input DataFrame.
        
    Returns:
        dict: Summary statistics.
    """
    summary = {
        "total_records": len(df),
        "unique_accounts": df['AccountNo'].nunique() if 'AccountNo' in df.columns else 0,
        "unique_customers": df['CustomerName'].nunique() if 'CustomerName' in df.columns else 0,
        "columns": list(df.columns),
        "missing_values": df.isnull().sum().to_dict(),
    }
    
    # Add numeric column statistics if available
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        summary["numeric_summary"] = df[numeric_cols].describe().to_dict()
    
    return summary
