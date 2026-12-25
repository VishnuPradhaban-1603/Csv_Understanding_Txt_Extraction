import pytest

from vendor_extractor.extractor import VendorExtractor
from vendor_extractor.rules import EXACT_MAPPINGS

extractor = VendorExtractor()


@pytest.mark.parametrize("description, vendor", [
    ("AMZN Mktp US*ZZ99", "AMAZON"),                                # known pattern
    ("UBER EATS HELP.UBER.COM CA", "UBER EATS"),                    # specific before general
    ("UBER TRIP CA", "UBER"),
    ("SQ *BLUE BOTTLE COFFEE SAN FRANCISCO CA", "BLUE BOTTLE COFFEE"),  # prefix and location
    ("TRADER JOES 552 NEW YORK NY", "TRADER JOES"),                 # store number
    ("ACME SUPPLY 415-555-1234 CA", "ACME SUPPLY"),                 # phone number
    ("STRIPE.IO", "STRIPE"),                                        # web address
    ("SHOPIFY.COM", "SHOPIFY"),
    ("https://www.shopify.com/bill", "SHOPIFY"),
])
def test_extract(description, vendor):
    assert extractor.extract(description) == vendor


@pytest.mark.parametrize("description, vendor", EXACT_MAPPINGS.items())
def test_every_exact_mapping(description, vendor):
    assert extractor.extract(description) == vendor


@pytest.mark.parametrize("description", ["", "   ", None, float("nan"), "***", "NEW YORK NY"])
def test_unknown(description):
    assert extractor.extract(description) == "UNKNOWN"
