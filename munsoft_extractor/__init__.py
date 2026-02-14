#!/usr/bin/env python
# coding: utf-8

"""
Munsoft Extractor Library
=========================
A library for extracting and parsing Munsoft report documents into structured DataFrames.

Usage:
    from munsoft_extractor import munsoft_to_dataframe
    df = munsoft_to_dataframe("path/to/munsoft_report.txt")
"""

from .main import munsoft_to_dataframe
from .core import (
    ingest_report,
    diagnose_report,
    clean_headers,
    extract_accounts,
    parse_account_row
)
from .parser import build_dataframe

__version__ = "1.0.0"
__author__ = "Sonwabile Sigwela"

__all__ = [
    "munsoft_to_dataframe",
    "ingest_report",
    "diagnose_report",
    "clean_headers",
    "extract_accounts",
    "parse_account_row",
    "build_dataframe",
]
