import pandas as pd
import pytest

from vendor_extractor.csv_processing import add_vendor_column
from vendor_extractor.main import main


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "bank.csv"
    path.write_text("Date,Description,Amount\n2025-06-01,LYFT RIDE,9\n2025-06-02,,5\n")
    return path


def test_vendor_is_next_to_description_and_input_is_unchanged():
    df = pd.DataFrame({"transaction_description": ["LYFT RIDE"], "Amount": [9]})
    assert list(add_vendor_column(df).columns) == ["transaction_description", "Vendor", "Amount"]
    assert "Vendor" not in df.columns


@pytest.mark.parametrize("columns, chosen, message", [
    (["Foo"], None, "No description column"),
    (["Foo"], "Bar", "'Bar' not found"),
    (["Description", "Vendor"], None, "already has"),
])
def test_clear_errors(columns, chosen, message):
    with pytest.raises(ValueError, match=message):
        add_vendor_column(pd.DataFrame({name: ["x"] for name in columns}), chosen)


def test_default_output_is_next_to_the_input(csv_file):
    main([str(csv_file)])
    assert list(pd.read_csv(csv_file.with_name("bank_with_vendors.csv"))["Vendor"]) == ["LYFT", "UNKNOWN"]


def test_chosen_output_file_is_used(csv_file, tmp_path):
    main([str(csv_file), str(tmp_path / "result.csv"), "--column", "Description"])
    assert (tmp_path / "result.csv").exists()
    assert not (tmp_path / "bank_with_vendors.csv").exists()


def test_never_overwrites_the_input(csv_file):
    before = csv_file.read_text()
    with pytest.raises(SystemExit):
        main([str(csv_file), str(csv_file)])
    assert csv_file.read_text() == before
