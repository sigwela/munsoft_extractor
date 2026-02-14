#!/usr/bin/env python
# coding: utf-8

"""
Setup script for Munsoft Extractor Library
This allows the package to be installed and imported from any Python IDE.
"""

from setuptools import setup, find_packages

# Read the contents of README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="munsoft-extractor",
    version="1.0.0",
    author="Sonwabile Sigwela",
    author_email="sigwelasonwabile@gmail.com",
    description="A library for extracting and parsing Munsoft report documents into structured DataFrames",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/sigwela/munsoft-extractor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    keywords="munsoft extractor parsing data dataframes reports",
    project_urls={
        "Bug Reports": "https://github.com/sigwela/munsoft-extractor/issues",
        "Source": "https://github.com/sigwela/munsoft-extractor",
    

    },
)
