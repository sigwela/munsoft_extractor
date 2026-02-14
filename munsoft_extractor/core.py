#!/usr/bin/env python
# coding: utf-8

"""
Core extraction functions for Munsoft reports.
This module contains the core stages 1-5 of the Munsoft pipeline.
"""

import re
from collections import Counter
from typing import List, Dict, Optional


# =============================================================================
# Stage 1: Data Ingestion
# =============================================================================

def ingest_report(file_path: str) -> List[str]:
    """
    Stage 1: Load raw Munsoft report from a text file.
    
    Args:
        file_path: Path to the Munsoft report text file.
        
    Returns:
        list[str]: Cleaned lines without newline characters.
        
    Raises:
        FileNotFoundError: If the file doesn't exist.
        UnicodeDecodeError: If the file encoding is not supported.
    """
    try:
        # Try UTF-8 first (most Munsoft exports use it)
        with open(file_path, "r", encoding="utf-8") as f:
            raw_lines = f.readlines()
    except UnicodeDecodeError:
        # Fallback for Latin-1 encoded Munsoft exports
        with open(file_path, "r", encoding="latin-1") as f:
            raw_lines = f.readlines()

    # Clean lines (strip newline & trailing spaces)
    lines = [line.rstrip("\n") for line in raw_lines]

    print(f"Ingest complete: {len(lines)} lines loaded from {file_path}")
    return lines


# =============================================================================
# Stage 2: Diagnostic
# =============================================================================

def diagnose_report(lines: List[str], verbose: bool = True) -> Dict:
    """
    Stage 2: Inspect Munsoft structure:
    - page markers (occurrence count + max page number)
    - repeated dates (dd/mm/yy) across file
    - repeated column headers
    
    Args:
        lines: List of lines from the Munsoft report.
        verbose: Whether to print diagnostic information.
        
    Returns:
        dict: Diagnostic information including page count, dates, headers, etc.
    """
    text = "\n".join(lines)

    # 1) Count only bona fide header lines to avoid false positives
    # Example header line in your file:
    # "MDC CSM.REPS ** Munsoft Live ** 17/09/25 12:08 PAGE 1"
    header_line_pat = re.compile(
        r"MDC\s+CSM\.REPS.*?\*\*\s*Munsoft\s+Live\s*\*\*.*?\bPAGE\s+(\d+)\b"
    )
    page_numbers = [int(n) for n in header_line_pat.findall(text)]
    page_occurrences = len(page_numbers)
    max_page_number = max(page_numbers) if page_numbers else 0

    # 2) Dates (dd/mm/yy) anywhere in file (quick scan)
    dates = re.findall(r"\b\d{2}/\d{2}/\d{2}\b", text)
    most_common_date = Counter(dates).most_common(1)

    # 3) Column header repetition
    header_pattern = r"Account No\s+Customer Name.*Last Payment\s*&\s*Date"
    header_matches = re.findall(header_pattern, text)

    diagnostics = {
        "page_occurrences": page_occurrences,
        "max_page_number": max_page_number,
        "min_page_number": min(page_numbers) if page_numbers else 0,
        "unique_dates": set(dates),
        "most_common_date": most_common_date,
        "header_repetitions": len(header_matches),
    }

    if verbose:
        print("\n🔍 REPORT DIAGNOSTICS")
        print("======================")
        print(f"Page headers found (occurrences): {page_occurrences}")
        print(f"Max page number (by header):      {max_page_number}")
        if page_numbers:
            print(f"First page #: {min(page_numbers)} | Last page #: {max(page_numbers)}")
        print("Unique dates (dd/mm/yy):", set(dates))
        print("Most common date:", most_common_date)
        print("Column header repetitions:", len(header_matches))
        print("======================\n")

    return diagnostics


# =============================================================================
# Stage 3: Clean Headers
# =============================================================================

def clean_headers(
    lines: List[str],
    remove_keywords: Optional[List[str]] = None,
    verbose: bool = True
) -> List[str]:
    """
    Stage 3: Remove repeated Munsoft headings, page headers,
    column headers, and blank lines.
    
    Also normalizes 'Last Payment & Date' at the end of data lines from:
        '1,500.00- 12/04/2022'
    to:
        '-1,500.00 - 12/04/2022'
    so that later we can split on ' - ' to get two separate columns.
    
    Args:
        lines: List of lines from the report.
        remove_keywords: Custom list of keywords to remove. 
                        If None, uses default Munsoft keywords.
        verbose: Whether to print status messages.
        
    Returns:
        list[str]: Cleaned lines with headers removed.
    """
    if remove_keywords is None:
        remove_keywords = [
            "Munsoft Live",
            "Consumer Report",
            "Account No Customer Name",
            "MDC  CSM.REPS",
            "PAGE",
        ]

    # Matches a combined "amount[-] date" at the END of a line
    # amount like 1,500.00 with optional trailing minus, followed by a space and dd/mm/yyyy
    last_pay_pattern = re.compile(
        r"(?P<amt>\d{1,3}(?:,\d{3})*\.\d{2})(?P<trailing_minus>-)?\s+(?P<date>\d{2}/\d{2}/\d{4})$"
    )

    cleaned = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if any(key in line for key in remove_keywords):
            continue

        # If the line ends with "amount- date", convert trailing minus to leading minus
        # and insert a clear ' - ' separator for downstream splitting
        m = last_pay_pattern.search(line)
        if m:
            amt = m.group("amt")
            neg = m.group("trailing_minus")
            date = m.group("date")
            signed_amt = f"-{amt}" if neg else amt
            # Replace the trailing match with normalized version
            line = last_pay_pattern.sub(f"{signed_amt} - {date}", line)

        cleaned.append(line)

    if verbose:
        print(f"Header cleaning complete: {len(cleaned)} lines remain")
    
    return cleaned


# =============================================================================
# Stage 4: Extract Accounts
# =============================================================================

def extract_accounts(
    clean_lines: List[str],
    account_pattern: Optional[str] = None,
    verbose: bool = True
) -> List[str]:
    """
    Stage 4: Extract only rows that start with a valid Munsoft account number.
    Valid formats observed: 8–10 digit numeric IDs.
    
    Args:
        clean_lines: List of cleaned lines from the report.
        account_pattern: Custom regex pattern for account numbers.
                        If None, uses default 8-10 digit pattern.
        verbose: Whether to print status messages.
        
    Returns:
        list[str]: Lines that start with valid account numbers.
    """
    if account_pattern is None:
        # Strict pattern: account number must start the line
        account_pattern = r"^\d{8,10}\b"

    account_regex = re.compile(account_pattern)

    accounts = []

    for line in clean_lines:
        if account_regex.match(line):
            accounts.append(line)

    if verbose:
        print(f"Account extraction complete: {len(accounts)} accounts found")
    
    return accounts


# =============================================================================
# Stage 5: Parse Account Row
# =============================================================================

def parse_account_row(
    line: str,
    column_slices: Optional[Dict[str, tuple]] = None
) -> Dict[str, str]:
    """
    Stage 5: Convert one Munsoft row into a dictionary (structured record).

    Fixed-width slices aligned to the report header:

        Account No            : [0:11]
        Customer Name         : [11:42]
        Status                : [42:58]
        Account Type          : [58:74]
        Erf Number            : [74:102]
        Unit Name & No.       : [102:123]   (not returned unless you need it later)
        Print Address         : [123:152]
        Outstanding Balance   : [152:183]
        Last Payment & Date   : [183:]

    Also splits the combined tail into:
        LastPayment, LastPaymentDate

    Supports either of these tail formats:
        '1,500.00- 12/04/2022'      (original trailing-minus)
        '-1,500.00 - 12/04/2022'    (normalized by Stage 3)
        
    Args:
        line: A single account row line from the report.
        column_slices: Custom column slices. If None, uses default slices.
        
    Returns:
        dict: Structured record with parsed fields.
    """
    if column_slices is None:
        # Default column slices (match header alignment)
        column_slices = {
            "account_no": (0, 11),
            "customer_name": (11, 42),
            "status": (42, 58),
            "account_type": (58, 74),
            "erf_number": (74, 102),
            "unit_name_no": (102, 123),
            "print_address": (123, 152),
            "outstanding_balance": (152, 183),
            "lastpay_and_date": (183, None),
        }

    # --- Fixed-width slices ---
    account_no = line[column_slices["account_no"][0]:column_slices["account_no"][1]].strip()
    customer_name = line[column_slices["customer_name"][0]:column_slices["customer_name"][1]].strip()
    status = line[column_slices["status"][0]:column_slices["status"][1]].strip()
    account_type = line[column_slices["account_type"][0]:column_slices["account_type"][1]].strip()
    erf_number = line[column_slices["erf_number"][0]:column_slices["erf_number"][1]].strip()
    # unit_name_no = line[102:123].strip()  # available if you need it later
    print_address = line[column_slices["print_address"][0]:column_slices["print_address"][1]].strip()
    outstanding_raw = line[column_slices["outstanding_balance"][0]:column_slices["outstanding_balance"][1]].strip()
    lastpay_and_date = line[column_slices["lastpay_and_date"][0]:].strip()

    # --- Separate last payment & date ---
    last_payment = ""
    last_payment_date = ""

    # Preferred split if Stage 3 normalized to " - "
    if " - " in lastpay_and_date:
        parts = lastpay_and_date.rsplit(" - ", 1)
        if len(parts) == 2:
            last_payment, last_payment_date = parts[0].strip(), parts[1].strip()
    else:
        # Fallback for original "amount- date" pattern
        m = re.search(r"(\d{1,3}(?:,\d{3})*\.\d{2}-?)\s+(\d{2}/\d{2}/\d{4})$", lastpay_and_date)
        if m:
            last_payment = m.group(1).strip()
            last_payment_date = m.group(2).strip()
        else:
            # Best-effort if neither pattern matched
            last_payment = lastpay_and_date

    return {
        "AccountNo": account_no,
        "CustomerName": customer_name,
        "Status": status,
        "AccountType": account_type,
        "ErfNumber": erf_number,          
        "PrintAddress": print_address,    
        "OutstandingBalance": outstanding_raw,
        "LastPayment": last_payment,
        "LastPaymentDate": last_payment_date,
    }
