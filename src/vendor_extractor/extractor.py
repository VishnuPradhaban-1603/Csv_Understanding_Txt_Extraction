"""Turn one transaction description into a vendor name."""
import csv
import re
from pathlib import Path

from vendor_extractor.rules import EXACT_MAPPINGS, PREFIXES, VENDOR_PATTERNS

LOCATIONS_FILE = Path(__file__).parent / "data" / "locations.csv"
UNKNOWN = "UNKNOWN"
DOMAIN = re.compile(r"([a-z0-9\-]+)\.(com|org|net|co|io|gov|edu)", re.IGNORECASE)


def _word_pattern(words):
    """Match any of the words, longest first, as whole words."""
    ordered = sorted(words, key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(map(re.escape, ordered)) + r")\b", re.IGNORECASE)


class VendorExtractor:
    def __init__(self, locations_file=LOCATIONS_FILE):
        with open(locations_file, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self._location_patterns = [
            _word_pattern({row[column] for row in rows if row[column]})
            for column in ("state_abb", "country_abb", "city")
        ]

    def extract(self, description):
        """Return the vendor name in capitals, or UNKNOWN."""
        if not isinstance(description, str) or not description.strip():
            return UNKNOWN
        description = description.strip()
        if description in EXACT_MAPPINGS:
            return EXACT_MAPPINGS[description]

        text = self._remove_prefixes(description)
        for pattern, vendor in VENDOR_PATTERNS:
            if re.match(pattern, text, re.IGNORECASE):
                return vendor

        without_noise = self._remove_locations(self._remove_links_and_phones(text))
        # If the web address was all there was, its name is the best answer.
        domain = DOMAIN.search(without_noise or re.sub(r"https?://(www\.)?", "", text))
        if domain:
            return domain.group(1).upper()
        return self._first_phrase(self._split_stuck_words(without_noise))

    @staticmethod
    def _remove_prefixes(text):
        for prefix in PREFIXES:
            text = re.sub(prefix, "", text, flags=re.IGNORECASE)
        return text.strip()

    @staticmethod
    def _remove_links_and_phones(text):
        for pattern in (r"https?://\S+", r"\S+\.com\S*", r"\d{3}-\d{3}-\d{4}", r"\d{10}"):
            text = re.sub(pattern, "", text)
        return text

    def _remove_locations(self, text):
        text = re.sub(r"\s+", " ", text).strip()
        for pattern in self._location_patterns:
            text = pattern.sub("", text)
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def _split_stuck_words(text):
        text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)            # "BlueBottle" -> "Blue Bottle"
        text = re.sub(r"([A-Z]{3,})(?=[A-Z][a-z])", r"\1 ", text)    # "ADOBESystems" -> "ADOBE Systems"
        return re.sub(r"(?<=[A-Za-z])(?=\d)", " ", text).strip()    # "STORE123" -> "STORE 123"

    @staticmethod
    def _first_phrase(text):
        """Take the words before a "*", a number or a two-letter code."""
        match = re.match(
            r"^([A-Za-z0-9][A-Za-z0-9\s'\-&.]*?)(?:\s*\*|\s+\d|\s+[A-Z]{2}(?:\s|$)|\s*$)", text)
        if match:
            vendor = re.sub(r"[*.\-]+$", "", match.group(1).strip()).strip()
            if vendor:
                return vendor.upper()
        first_word = re.sub(r"[^A-Za-z0-9'\-&]", "", text.split()[0]) if text else ""
        return first_word.upper() or UNKNOWN
