"""Add a Vendor column to a table of transactions."""
import logging

from vendor_extractor.extractor import UNKNOWN, VendorExtractor

logger = logging.getLogger(__name__)

# Column names recognised automatically, ignoring case and underscores.
DESCRIPTION_COLUMNS = ["description", "desc", "transaction description", "merchant",
                       "vendor description", "details"]


def find_description_column(columns):
    normalized = {str(column).lower().replace("_", " ").strip(): column for column in reversed(list(columns))}
    for name in DESCRIPTION_COLUMNS:
        if name in normalized:
            return normalized[name]
    raise ValueError(f"No description column found. Choose one with --column: {', '.join(map(str, columns))}")


def add_vendor_column(df, description_column=None):
    """Return a copy of df with a Vendor column next to the description."""
    if description_column is None:
        description_column = find_description_column(df.columns)
    elif description_column not in df.columns:
        raise ValueError(f"Column '{description_column}' not found. Available: {', '.join(map(str, df.columns))}")
    if "Vendor" in df.columns:
        raise ValueError("The file already has a 'Vendor' column. Rename or remove it first.")

    result = df.copy()
    vendors = df[description_column].map(VendorExtractor().extract)
    result.insert(df.columns.get_loc(description_column) + 1, "Vendor", vendors)

    unknown = result[result["Vendor"] == UNKNOWN]
    logger.info("%d rows, %d different vendors, %d unknown",
                len(result), result["Vendor"].nunique(), len(unknown))
    for index, description in unknown[description_column].items():
        logger.warning("Unknown vendor in CSV row %s: %s", index + 2, description)  # +2: header, counting from 1
    return result
