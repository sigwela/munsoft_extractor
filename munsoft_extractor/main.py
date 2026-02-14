#!/usr/bin/env python
# coding: utf-8

"""
Main pipeline module for Munsoft reports.
This module contains the full pipeline function (Stage 7).
"""

import pandas as pd
from typing import List, Dict, Optional, Callable

from .core import (
    ingest_report,
    diagnose_report,
    clean_headers,
    extract_accounts,
    parse_account_row
)
from .parser import build_dataframe, clean_dataframe


def munsoft_to_dataframe(
    file_path: str,
    run_diagnostics: bool = True,
    clean_df: bool = True,
    remove_keywords: Optional[List[str]] = None,
    account_pattern: Optional[str] = None,
    column_slices: Optional[Dict[str, tuple]] = None,
    normalize_categoricals: bool = True,
    verbose: bool = True
) -> pd.DataFrame:
    """
    Full Munsoft Pipeline:
    TXT → Clean DataFrame

    Orchestrates Stages 1–6:
      1) ingest_report
      2) diagnose_report
      3) clean_headers
      4) extract_accounts
      5) parse_account_row (inside build_dataframe)
      6) build_dataframe
      
    Args:
        file_path: Path to the Munsoft report text file.
        run_diagnostics: Whether to run diagnostic analysis on the report.
        clean_df: Whether to apply additional DataFrame cleaning.
        remove_keywords: Custom keywords to remove during header cleaning.
        account_pattern: Custom regex pattern for account number detection.
        column_slices: Custom column slices for parsing.
        normalize_categoricals: Whether to normalize categorical columns to Title Case.
        verbose: Whether to print status messages.
        
    Returns:
        pd.DataFrame: Clean DataFrame with parsed Munsoft data.
        
    Raises:
        FileNotFoundError: If the file doesn't exist.
        ValueError: If any stage of the pipeline fails.
    """
    if verbose:
        print("=" * 50)
        print("MUNSOFT EXTRACTOR PIPELINE")
        print("=" * 50)
    
    # Stage 1: Ingest
    if verbose:
        print("\n[Stage 1] Loading report...")
    lines = ingest_report(file_path)
    if not lines:
        raise ValueError("Ingest returned no lines. Check the file path or encoding.")

    # Stage 2: Diagnose
    if run_diagnostics:
        if verbose:
            print("\n[Stage 2] Running diagnostics...")
        diagnose_report(lines, verbose=verbose)

    # Stage 3: Remove page/column headers & blanks
    if verbose:
        print("\n[Stage 3] Cleaning headers...")
    clean_lines = clean_headers(lines, remove_keywords=remove_keywords, verbose=verbose)
    if not clean_lines:
        raise ValueError("After header cleaning, no lines remain. Check removal patterns.")

    # Stage 4: Keep rows that start with account number
    if verbose:
        print("\n[Stage 4] Extracting account rows...")
    account_rows = extract_accounts(clean_lines, account_pattern=account_pattern, verbose=verbose)
    if not account_rows:
        raise ValueError("No account rows detected. Verify the account number pattern.")

    # Stage 5 + 6: Parse rows → DataFrame
    if verbose:
        print("\n[Stage 5-6] Building DataFrame...")
    
    # Create a custom parse function with custom column slices if provided
    if column_slices is not None:
        def custom_parse(line):
            return parse_account_row(line, column_slices=column_slices)
        parse_func = custom_parse
    else:
        parse_func = None
    
    df = build_dataframe(
        account_rows, 
        parse_function=parse_func,
        normalize_categoricals=normalize_categoricals,
        verbose=verbose
    )

    # Stage 7: Additional DataFrame cleaning
    if clean_df:
        if verbose:
            print("\n[Stage 7] Cleaning DataFrame...")
        df = clean_dataframe(df, verbose=verbose)

    if verbose:
        print("\n" + "=" * 50)
        print("Munsoft pipeline complete!")
        print(f"Total records extracted: {len(df)}")
        print("=" * 50)

    return df


def process_multiple_files(
    file_paths: List[str],
    combine: bool = True,
    **kwargs
) -> pd.DataFrame:
    """
    Process multiple Munsoft report files and return DataFrames.
    
    Args:
        file_paths: List of paths to Munsoft report files.
        combine: Whether to combine all DataFrames into one.
                If False, returns a list of DataFrames.
        **kwargs: Additional arguments passed to munsoft_to_dataframe.
        
    Returns:
        pd.DataFrame or List[pd.DataFrame]: Combined or individual DataFrames.
    """
    dataframes = []
    
    for file_path in file_paths:
        df = munsoft_to_dataframe(file_path, **kwargs)
        dataframes.append(df)
    
    if combine:
        return pd.concat(dataframes, ignore_index=True)
    else:
        return dataframes


# Convenience function for quick extraction
def extract(file_path: str, **kwargs) -> pd.DataFrame:
    """
    Quick extraction function - shorthand for munsoft_to_dataframe.
    
    Args:
        file_path: Path to the Munsoft report text file.
        **kwargs: Additional arguments passed to munsoft_to_dataframe.
        
    Returns:
        pd.DataFrame: Clean DataFrame with parsed Munsoft data.
    """
    return munsoft_to_dataframe(file_path, **kwargs)
