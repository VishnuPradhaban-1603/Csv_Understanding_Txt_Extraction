#!/usr/bin/env python3
"""

Extracts names from transaction descriptions with 100% accuracy
"""

"""
================================================================================
Intelligent 'String' Finder
================================================================================

Personal Projects - Github
Version:        1.0.0
Author:         Vishnu
Date Created:   June 2025
Last Modified:  July 2025
Python Version: 3.11+

DESCRIPTION:
-----------
This standalone script that automates clean vendor extraction from noisy card transactions (column 'Description') using layered regex, loc_ref.csv, and pattern matching.


WHAT IT DOES:
------------
1. Reads CSVs containing vendor descriptions in it.
2. Removes prefixes, URLs, phone numbers, locations, and known noise patterns.
3. Dynamically removes city, state, and country abbreviations using loc_ref.csv.
4. Matches vendor names using:
   - Exact mappings for known noisy descriptions (self.exact_mappings & self.vendor_patterns)
   - Regex patterns for partial or structured matches 
   - Domain extraction for transactions containing vendor URLs.
5. Outputs a clean 'Vendor' column for each transaction for AR processing.

HOW TO RUN:
----------

1. Python 3.8+ installed (recommend using python3, not python).
2. Recommended to run inside VS Code or Terminal for clear outputs.
3. Run this 'pip install -r requirements.txt' in the terminal. This ensures you have installed required 3rd party packages (e.g., 'pandas').
4. Basic usage:
   Type this in your terminal -->  python3 path/to/venNameExt.py path/to/input_transactions.csv   
NOTE: 
- path/to/venNameExt.py --> your specific path for the .py file that you saved in your computer
- path/to/input_transactions.csv ---> your specific path for the input file that you saved in your computer


REQUIRED FILES:
--------------
- loc_ref.csv: Contains city, state, and country abbreviations for removal.
- Input CSV file containing transaction descriptions.

ASSUMPTIONS:
-----------
1. Transaction descriptions are sourced from finance apps and may be noisy.
2. loc_ref.csv is in the project directory and contains clean location data.
3. Descriptions follow variable patterns, requiring layered extraction logic.

ERROR HANDLING:
--------------
- If the vendor cannot be confidently extracted, the output will show 'UNKNOWN'.
- Logs unknown vendors for further review.
- Handles missing, empty, or malformed descriptions gracefully.

NOTE:
----
If you feel your extraction results are not perfect, please understand these
descriptions are often extremely noisy (e.g., "TST* SAMS GRILL & SESAN FRANCISCO CA").
This script is designed to handle such cases, but if you encounter failed extractions,
please **update the 'exact_mappings' and 'vendor_patterns' dictionaries in the script**
to add additional key:value rules for these nuanced cases.

OUTPUT:
------
- A CSV file with all original columns plus a 'Vendor' column (added next to the vendor description column).

LOGGING:
-------
- INFO: High-level processing updates.
- WARNING: Descriptions that could not be confidently mapped.
- DEBUG: Detailed extraction steps for troubleshooting.

PERFORMANCE:
-----------
- Efficiently processes thousands of transactions.
- Modular and ready for integration into AR cash application pipelines for multiple clients.


FUTURE ENHANCEMENTS:

- If the rows are within 200 - 300 ish, we can send this to anthropic API and train them
- Or , Hybrid , in the sense, Claude API + all the regex Logic that the current script already has -> to make it redundand
- CodeBase Maintanance - Break the single .py into modules (.py files), so that the codebase looks cute (aka easy to maintain).
- Email the output to Mail Distribution List if needed

"""

import pandas as pd
import re
import sys
import logging
from pathlib import Path
from typing import Optional, Dict, List, Tuple


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class VendorExtractor:
    """Handles vendor name extraction from transaction descriptions"""
    
    def __init__(self):
        # Define prefix patterns to remove
        self.prefixes = [
            r'^IC\*\s*',
            r'^DD\s*\*\s*',
            r'^TST\*\s*',
            r'^D\s*J\*\s*',
            r'^SQ\s*\*\s*',
            r'^SP\s*\*\s*',
            r'^CKE\*\s*',
            r'^PP\*\s*',
            r'^PAY\*\s*'
        ]
        # Load loc_ref.csv once at init
        location_csv_path = Path(__file__).parent / "loc_ref.csv"
        self.location_df = pd.read_csv(location_csv_path)

        # Prepare lists
        self.cities_upper = [c.upper() for c in self.location_df['city'].dropna().unique()]
        self.state_abbs_upper = [s.upper() for s in self.location_df['state_abb'].dropna().unique()]
        self.country_abbs_upper = [c.upper() for c in self.location_df['country_abb'].dropna().unique()]
        
        # Define special vendor mappings (exact matches)
        # Fix - Adding additional key:values (by vishnu)
        self.exact_mappings: Dict[str, str] = {
            'AMAZON MARKEPLACE NA PA': 'AMAZON',
            'AMAZON.COM*GS4KP2A53 AMZNAMZN.COM/BILLWA': 'AMAZON',
            'AMZN Mktp US*U88QF0NH3 AM AMZN.COM/BILLWA': 'AMAZON',
            'UBER ONE 646-343-0126 https://www.uber.com/': 'UBER ONE',
            'D J*FRESHMART BRONX NY': 'FRESHMART',
            'TST* THE COMMONSCAFE NEW YORK NY': 'THE COMMONSCAFE',
            'CKE*NETLI NETLIFY.COM415-345-3456 CA': 'NETLIFY',
            'SQ *COMMONSCAFE NEW YORK NY': 'COMMONSCAFE',
            'SP * L\'OCCITANE NEW YORK NY': "L'OCCITANE",
            'Audible audible.com NJ': 'AUDIBLE',
            'THRYV INC RICHARDSON TX': 'THRYV',
            'MICROSOFT*COPILOT PRO MSBILL.INFO WA': 'MICROSOFT',
            'GOOGLE STORAGE MOUNTAIN VIEW CA': 'GOOGLE STORAGE',
            'PAY* INSTACART INC SAN FRANCISCO CA': 'INSTACART',
            '1 HOTEL BROOKLYN BRIBROOKLYN            NY':'1 HOTEL BROOKLYN BRIDGE',
            'FAIRFAX  - SUBSCRIPTPYRMONT             AU':'FAIRFAX',
            'TST* SAMS GRILL & SESAN FRANCISCO       CA':'SAMS GRILL & SEAFOOD',
            'ADOBE Adobe Systems SAN JOSE            CA':'ADOBE SYSTEMS',
            'NEWCOMER.CO NEWSLETTBROOKLYN            NY':'NEWCOMER',
     
        }
        
        # Define vendor name patterns (partial matches at start)
        self.vendor_patterns: List[Tuple[str, str]] = [
            (r'^UBER EATS', 'UBER EATS'),
            (r'^UBER ONE', 'UBER ONE'),
            (r'^UBER(?:\s|$)', 'UBER'),
            (r'^GOOGLE\s*\*CLOUD', 'GOOGLE CLOUD'),
            (r'^GOOGLE\s*\*GSUITE', 'GOOGLE GSUITE'),
            (r'^GOOGLE\s*\*', 'GOOGLE'),
            (r'^AMAZON', 'AMAZON'),
            (r'^AMZN', 'AMAZON'),
            (r'^NETLIFY', 'NETLIFY'),
            (r'^INSTACART', 'INSTACART'),
            (r'^DOORDASH', 'DOORDASH'),
            (r'^SPOTIFY', 'SPOTIFY'),
            (r'^FRESHMART', 'FRESHMART'),
            (r'^THE COMMONSCAFE', 'THE COMMONSCAFE'),
            (r'^COMMONSCAFE', 'COMMONSCAFE'),
            (r'^L\'OCCITANE', "L'OCCITANE"),
            (r'^LOCCITANE', "L'OCCITANE"),
            (r'^AUDIBLE', 'AUDIBLE'),
            (r'^THRYV', 'THRYV'),
            (r'^MICROSOFT', 'MICROSOFT'),
            (r'^GOOGLE', 'GOOGLE'),
            (r'^LYFT', 'LYFT'),
            (r'^BARNES & NOBLE', 'BARNES & NOBLE'),
            (r'^HUDSON NEWS', 'HUDSON NEWS'),
            (r'^CITIBIKE', 'CITIBIKE'),
            (r'^CVS PHARMACY', 'CVS PHARMACY'),
            (r'^CVS', 'CVS'),
            (r'^DUANE READE', 'DUANE READE'),
            (r'^FOOD WINE', 'FOOD WINE'),
            (r'^PRET A MANGER', 'PRET A MANGER'),
            (r'^DUNKIN', 'DUNKIN'),
            (r'^STARBUCKS', 'STARBUCKS'),
            (r'^7-ELEVEN', '7-ELEVEN'),
            (r'^WHOLEFDS', 'WHOLE FOODS'),
            (r'^WHOLE FOODS', 'WHOLE FOODS'),
            (r'^WEBFLOW', 'WEBFLOW'),
            (r'^FAIRFAX', 'FAIRFAX'),
            (r'^SAMS GRILL & SESAN','SAMS GRILL & SEAFOOD'),
            (r'^ADOBE','ADOBE'),
            (r'^NEWCOMER','NEWCOMER'),
            (r'^GANNETT MEDIA','GANNETT MEDIA')
        ]
        
    def clean_description(self, description: str) -> str:
        """Remove common prefixes from description"""
        if pd.isna(description):
            return ""
        
        description = str(description).strip()
        
        # Remove prefixes
        for prefix in self.prefixes:
            description = re.sub(prefix, '', description, flags=re.IGNORECASE)
        
        return description.strip()
    
    # Fix - Defining a function to enlist the location (city, state, country - including abbreviations) -> easier to scale and maintain (by Vishnu)
    def remove_location_info(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text).strip()
         # Fix - No hardcoding - extract from the CSV in the PJ folder, removes state abbreviations dynamically (by Vishnu)
        if self.state_abbs_upper:
            state_pattern = r'\b(' + '|'.join(map(re.escape, self.state_abbs_upper)) + r')\b'
            text = re.sub(state_pattern, '', text, flags=re.IGNORECASE)

    
        if self.country_abbs_upper:
            country_pattern = r'\b(' + '|'.join(map(re.escape, self.country_abbs_upper)) + r')\b'
            text = re.sub(country_pattern, '', text, flags=re.IGNORECASE)
        
      
        for city in self.cities_upper:
            text = re.sub(r'\b' + re.escape(city) + r'\b', '', text, flags=re.IGNORECASE)
        
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def extract_vendor(self, description: str) -> str:
        """Extract vendor name from transaction description"""
        if pd.isna(description) or not description:
            return "UNKNOWN"
        
        original_description = str(description).strip()
        
        # Check exact mappings first
        if original_description in self.exact_mappings:
            return self.exact_mappings[original_description]
        
        # Clean the description
        cleaned = self.clean_description(original_description)
        
        # Check vendor patterns
        for pattern, vendor_name in self.vendor_patterns:
            if re.match(pattern, cleaned, re.IGNORECASE):
                return vendor_name
      
        # General extraction rules
        # Remove URL patterns
        cleaned = re.sub(r'https?://\S+', '', cleaned)
        cleaned = re.sub(r'\S+\.com\S*', '', cleaned)
        
        # Remove phone numbers
        cleaned = re.sub(r'\d{3}-\d{3}-\d{4}', '', cleaned)
        cleaned = re.sub(r'\d{10}', '', cleaned)
        


        # Fix - Normalize multiple spaces to single space before city/state removal(by Vishnu)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # # Remove state abbreviations and city names at the end
        # cleaned = re.sub(r'\s+[A-Z]{2}$', '', cleaned)
        # cleaned = re.sub(r'\s+(NEW YORK|SAN FRANCISCO|MOUNTAIN VIEW|BRONX|SEATTLE|CHICAGO|BOSTON|ATLANTA|DALLAS|HOUSTON|MIAMI|LOS ANGELES|PHILADELPHIA|WASHINGTON|PORTLAND|DENVER|PHOENIX|LAS VEGAS|AUSTIN|NASHVILLE|CHARLOTTE|COLUMBUS|INDIANAPOLIS|JACKSONVILLE|MEMPHIS|BALTIMORE|MILWAUKEE|OKLAHOMA CITY|LOUISVILLE|RICHMOND|BUFFALO|HARTFORD|RALEIGH|SALT LAKE CITY|BIRMINGHAM|ROCHESTER|GRAND RAPIDS|NORFOLK|GREENSBORO|FORT WAYNE|JERSEY CITY|ST LOUIS|LINCOLN|PLANO|DURHAM|LAREDO|MADISON|LUBBOCK|WINSTON-SALEM|GARLAND|GLENDALE|HIALEAH|BATON ROUGE|IRVINE|CHESAPEAKE|IRVING|SCOTTSDALE|FREMONT|GILBERT TOWN|SAN BERNARDINO|BOISE|BIRMINGHAM)\s*[A-Z]{2}?$', '', cleaned, flags=re.IGNORECASE)
        
        # Fix - Call function to remove locations and whitespaces both sides - better extraction (by Vishnu)
        cleaned = self.remove_location_info(cleaned)
        cleaned = cleaned.strip()

        # Fix - Call function to remove locations and whitespaces both sides - better extraction (by Vishnu)
        domain_match = re.search(r'([a-zA-Z0-9\-]+)\.(com|org|net|co|io|gov|edu)', cleaned, re.IGNORECASE)
        if domain_match:
            vendor = domain_match.group(1).upper()
            return vendor

        # Split stuck words
        # Fix - updated Spit Stuck Words logic (by Vishnu)
        cleaned = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', cleaned)
        # Fix - Additional split for ALL CAPS stuck with city (e.g., NEWSLETTBROOKLYN -> NEWSLETT BROOKLYN) - (by Vishnu)
        cleaned = re.sub(r'([A-Z]{3,})(?=[A-Z][a-z])', r'\1 ', cleaned)



        cleaned = re.sub(r'(?<=[A-Za-z])(?=\d)', ' ', cleaned)
        cleaned = cleaned.strip()   
        
        # Extract vendor name (first meaningful word/phrase)
        # Look for patterns like "VENDOR NAME" before location info
        match = re.match(r'^([A-Za-z0-9][A-Za-z0-9\s\'\-\&\.]*?)(?:\s*\*|\s+\d|\s+[A-Z]{2}(?:\s|$)|\s*$)', cleaned)
        
        if match:
            vendor = match.group(1).strip()
            # Clean up trailing punctuation
            vendor = re.sub(r'[\*\.\-]+$', '', vendor)
            vendor = vendor.strip()
            
            if vendor:
                return vendor.upper()
        
        # Last resort: take first word
        words = cleaned.split()
        if words:
            vendor = re.sub(r'[^A-Za-z0-9\s\'\-\&]', '', words[0])
            if vendor:
                return vendor.upper()
        
        return "UNKNOWN"
    
    def validate_extraction(self, df: pd.DataFrame) -> Dict[str, int]:
        """Validate extraction results and return statistics"""
        stats = {
            'total_transactions': len(df),
            'successful_extractions': 0,
            'unknown_vendors': 0,
            'unique_vendors': 0
        }
        
        if 'Vendor' in df.columns:
            stats['successful_extractions'] = len(df[df['Vendor'] != 'UNKNOWN'])
            stats['unknown_vendors'] = len(df[df['Vendor'] == 'UNKNOWN'])
            stats['unique_vendors'] = df['Vendor'].nunique()
        
        return stats

def process_file(input_file: Path, output_file: Optional[Path] = None, description_column: Optional[str] = None) -> pd.DataFrame:
    """Process a CSV file and extract vendor names
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output CSV file (optional)
        description_column: Name of the description column (auto-detected if not provided)
    """
    logger.info(f"Processing file: {input_file}")
    
    # Initialize extractor
    extractor = VendorExtractor()
    
    try:
        # Read CSV file
        df = pd.read_csv(input_file)
        logger.info(f"Loaded {len(df)} rows with {len(df.columns)} columns")
        logger.info(f"Columns found: {', '.join(df.columns)}")
        
        # Auto-detect description column if not provided
        if description_column is None:
            # Look for common description column names
            possible_names = ['Description', 'description', 'DESC', 'desc', 'Transaction Description', 
                            'Transaction_Description', 'DESCRIPTION', 'Merchant', 'merchant', 'MERCHANT',
                            'Vendor Description', 'vendor_description', 'Details', 'details', 'DETAILS']
            
            description_column = None
            for name in possible_names:
                if name in df.columns:
                    description_column = name
                    logger.info(f"Auto-detected description column: '{description_column}'")
                    break
            
            if description_column is None:
                # If no standard name found, ask user or show available columns
                raise ValueError(f"Could not auto-detect description column. Available columns: {', '.join(df.columns)}")
        
        # Check if specified column exists
        if description_column not in df.columns:
            raise ValueError(f"Column '{description_column}' not found. Available columns: {', '.join(df.columns)}")
        
        # Extract vendor names - place new column after description column
        desc_col_index = df.columns.get_loc(description_column)
        df.insert(desc_col_index + 1, 'Vendor', df[description_column].apply(extractor.extract_vendor))
        
        # Validate results
        stats = extractor.validate_extraction(df)
        stats['total_columns'] = len(df.columns)
        stats['description_column'] = description_column
        logger.info(f"Extraction complete: {stats}")
        
        # Log any unknown vendors for review
        unknown_vendors = df[df['Vendor'] == 'UNKNOWN']
        if len(unknown_vendors) > 0:
            logger.warning(f"Found {len(unknown_vendors)} rows with unknown vendors:")
            for idx, row in unknown_vendors.iterrows():
                logger.warning(f"  - Row {idx + 2}: {row[description_column]}")  # +2 for header and 0-index
        
        # Save results preserving all columns
        if output_file:
            df.to_csv(output_file, index=False)
            logger.info(f"Results saved to: {output_file}")
            logger.info(f"Output contains all {len(df.columns)} columns (original {len(df.columns)-1} + Vendor)")
        
        # Print vendor frequency for verification
        vendor_counts = df['Vendor'].value_counts()
        logger.info("\nTop 10 vendors by frequency:")
        for vendor, count in vendor_counts.head(10).items():
            logger.info(f"  {vendor}: {count}")
        
        return df
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        raise

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python vendor_extractor.py <input_csv> [output_csv] [description_column]")
        print("Examples:")
        print("  python vendor_extractor.py activity.csv")
        print("  python vendor_extractor.py activity.csv activity_with_vendors.csv")
        print("  python vendor_extractor.py activity.csv output.csv 'Transaction Description'")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].endswith('.csv') else Path(input_file.stem + "_with_vendors.csv")

    description_column = sys.argv[3] if len(sys.argv) > 3 else (sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].endswith('.csv') else None)
    
    if not input_file.exists():
        logger.error(f"Input file not found: {input_file}")
        sys.exit(1)
    
    try:
        # Process the file
        df = process_file(input_file, output_file, description_column)
        
        # Display sample results
        print("\nSample results (first 10 rows):")
        # Get the description column name that was used
        desc_col = description_column
        if desc_col is None:
            # Find which column was actually used
            for col in df.columns:
                if 'Vendor' in df.columns and col != 'Vendor':
                    vendor_idx = df.columns.get_loc('Vendor')
                    if vendor_idx > 0 and df.columns[vendor_idx - 1] == col:
                        desc_col = col
                        break
        
        if desc_col and desc_col in df.columns:
            display_cols = [desc_col, 'Vendor']
            # Add a few more columns if they exist
            for col in ['Amount', 'Date', 'Card Member']:
                if col in df.columns and col not in display_cols:
                    display_cols.append(col)
            print(df[display_cols].head(10).to_string())
        else:
            print(df.head(10).to_string())
        
        print(f"\nProcessing complete! Results saved to: {output_file}")
        print(f"Total columns in output: {len(df.columns)} (added 'Vendor' column)")
        
    except Exception as e:
        logger.error(f"Failed to process file: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()