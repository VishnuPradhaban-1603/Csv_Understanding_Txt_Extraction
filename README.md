csv Doc Understanding Automation

Author: Vishnu 
Version: v1.0.0
Release: July 2025

⸻

What is this automation?

This standalone Python automation cleans and extracts vendor names with high accuracy from noisy credit card transaction descriptions using layered regex, CSV-driven location stripping, exact mappings, and structured pattern matching.

It is designed for Account Reconciliation Automation.

⸻

What this automation aims to achieve
	•	Automate clean vendor extraction from messy card transaction data.
	•	Remove prefixes, URLs, phone numbers, locations, and noise patterns consistently.
	•	Use dynamic city, state, and country abbreviation removal.
	•	Support AR teams by preparing transactions for accurate vendor-based processing.
	•	Ensure scalability for different clients with consistent output formatting.

⸻

How to run on your machine
	1.	Clone or copy the project folder to your machine.
	2.	Ensure Python 3.8+ is installed.
	3.	Install required packages using:


    pip install -r requirements.txt


    4.	Place your input transaction CSV (with a description column) inside the project folder.
	5.	Run the script using:


    python vendor_extractor.py path/to/input_transactions.csv

    	•	loc_ref.csv (containing city, state, and country abbreviations for clean removal)
	•	Input CSV containing the transaction descriptions

⸻

Output
	•	A CSV with all original columns plus a new Vendor column placed next to your description column.
	•	Logs showing processing summaries and unknown vendors for manual review.
	•	Prints a table of sample outputs for quick verification.

⸻

Logging and error handling
	•	INFO: Shows high-level processing updates and summary statistics.
	•	WARNING: Highlights transactions where the vendor could not be confidently extracted.
	•	DEBUG: Available for troubleshooting if needed.
	•	Gracefully handles missing columns, malformed rows, and empty data.

⸻

Versioning details

Current Version: v1.0.0

Format: vMAJOR.MINOR.PATCH
	•	MAJOR: Breaking changes or architecture changes
	•	MINOR: New features in a backward-compatible manner
	•	PATCH: Bug fixes or minor improvements

⸻

Branching Strategy
	•	main: Stable, production-ready code.
	•	dev: Active development.
	•	feature/<feature_name>: For new feature enhancements.
	•	bugfix/<issue_name>: For fixing specific issues.

⸻

Future enhancements
	•	Integration with Claude API for fallback extraction on smaller files.
	•	Modularization into structured .py files for maintainability.
	•	Optional automated email of outputs to AR teams.
	•	Cloud deployment for clients needing centralized vendor cleaning.

⸻

Support

For enhancements, support, or issues:
	•	Contact Vishnu email.
	•	Update issues directly in the repository’s tracker for transparency and prioritization.

⸻

Example

Input:
Description: TST* SAMS GRILL & SESAN FRANCISCO CA

Output:
Description: TST* SAMS GRILL & SESAN FRANCISCO CA - SAMS GRILL & SEAFOOD




⸻

This automation saves manual hours and ensures your AR reconciliation processes remain accurate, scalable, and audit-friendly across all Propeller clients.

Any questinos,, DM Vishnu Vishnujordanms24@gmail.com
