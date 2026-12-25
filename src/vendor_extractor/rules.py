"""Matching rules. Edit this file to teach the extractor new vendors."""

# Payment processor codes removed from the start, such as "SQ *" for Square.
PREFIXES = [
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

# Whole descriptions with a known answer. Checked first; must match exactly.
EXACT_MAPPINGS = {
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
    '1 HOTEL BROOKLYN BRIBROOKLYN            NY': '1 HOTEL BROOKLYN BRIDGE',
    'FAIRFAX  - SUBSCRIPTPYRMONT             AU': 'FAIRFAX',
    'TST* SAMS GRILL & SESAN FRANCISCO       CA': 'SAMS GRILL & SEAFOOD',
    'ADOBE Adobe Systems SAN JOSE            CA': 'ADOBE SYSTEMS',
    'NEWCOMER.CO NEWSLETTBROOKLYN            NY': 'NEWCOMER',
}

# (pattern, vendor) pairs, tried from top to bottom. Put specific patterns
# above general ones: "UBER EATS" has to come before "UBER".
VENDOR_PATTERNS = [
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
    (r'^SAMS GRILL & SESAN', 'SAMS GRILL & SEAFOOD'),
    (r'^ADOBE', 'ADOBE'),
    (r'^NEWCOMER', 'NEWCOMER'),
    (r'^GANNETT MEDIA', 'GANNETT MEDIA')
]
