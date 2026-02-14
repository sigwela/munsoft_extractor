#!/usr/bin/env python
# coding: utf-8

"""
Configuration module for Munsoft Extractor.
This module contains default configurations and patterns for different Munsoft document types.
"""

from typing import Dict, List, Tuple


# =============================================================================
# Default Configuration
# =============================================================================

DEFAULT_REMOVE_KEYWORDS = [
    "Munsoft Live",
    "Consumer Report",
    "Account No Customer Name",
    "MDC  CSM.REPS",
    "PAGE",
]

DEFAULT_ACCOUNT_PATTERN = r"^\d{8,10}\b"

DEFAULT_COLUMN_SLICES = {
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

# =============================================================================
# Pre-defined Configurations for Different Munsoft Document Types
# =============================================================================

MUNSOFT_DOCUMENT_CONFIGS = {
    "consumer_report": {
        "name": "Consumer Report",
        "description": "Standard Munsoft consumer/credit report",
        "remove_keywords": DEFAULT_REMOVE_KEYWORDS,
        "account_pattern": r"^\d{8,10}\b",
        "column_slices": DEFAULT_COLUMN_SLICES,
    },
    
    "business_report": {
        "name": "Business Report",
        "description": "Munsoft business account report",
        "remove_keywords": DEFAULT_REMOVE_KEYWORDS + ["Business Account"],
        "account_pattern": r"^\d{8,12}\b",  # Business accounts may have more digits
        "column_slices": DEFAULT_COLUMN_SLICES,
    },
    
    "property_report": {
        "name": "Property Report",
        "description": "Munsoft property/erf report",
        "remove_keywords": DEFAULT_REMOVE_KEYWORDS + ["Property Details"],
        "account_pattern": r"^\d{6,10}\b",
        "column_slices": {
            "account_no": (0, 11),
            "property_address": (11, 80),
            "erf_number": (80, 102),
            "unit_number": (102, 123),
            "owner_name": (123, 180),
            "outstanding_balance": (180, 210),
            "last_payment": (210, None),
        },
    },
}


def get_config(document_type: str = "consumer_report") -> Dict:
    """
    Get configuration for a specific Munsoft document type.
    
    Args:
        document_type: Type of Munsoft document ('consumer_report', 'business_report', 'property_report')
                      or 'default' for consumer report.
        
    Returns:
        dict: Configuration dictionary for the document type.
        
    Raises:
        ValueError: If document_type is not recognized.
    """
    if document_type == "default":
        document_type = "consumer_report"
    
    if document_type not in MUNSOFT_DOCUMENT_CONFIGS:
        raise ValueError(
            f"Unknown document type: {document_type}. "
            f"Available types: {list(MUNSOFT_DOCUMENT_CONFIGS.keys())}"
        )
    
    return MUNSOFT_DOCUMENT_CONFIGS[document_type].copy()


def create_custom_config(
    name: str,
    description: str = "",
    remove_keywords: List[str] = None,
    account_pattern: str = None,
    column_slices: Dict[str, Tuple[int, int]] = None
) -> Dict:
    """
    Create a custom configuration for a Munsoft document type.
    
    Args:
        name: Name of the document type.
        description: Description of the document type.
        remove_keywords: List of keywords to remove during header cleaning.
        account_pattern: Regex pattern for detecting account numbers.
        column_slices: Dictionary mapping field names to column position tuples.
        
    Returns:
        dict: Custom configuration dictionary.
    """
    return {
        "name": name,
        "description": description,
        "remove_keywords": remove_keywords or DEFAULT_REMOVE_KEYWORDS,
        "account_pattern": account_pattern or DEFAULT_ACCOUNT_PATTERN,
        "column_slices": column_slices or DEFAULT_COLUMN_SLICES,
    }


def register_custom_config(configs: Dict[str, Dict]):
    """
    Register custom configurations for additional Munsoft document types.
    
    Args:
        configs: Dictionary of custom configurations to add.
                Keys are document type names, values are configuration dictionaries.
    """
    MUNSOFT_DOCUMENT_CONFIGS.update(configs)
