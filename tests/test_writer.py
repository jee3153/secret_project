from utils import save_csv_file
import pytest
from writer import Writer
from pathlib import Path
from unittest.mock import Mock


"""
Unit tests for writer.
"""


@pytest.fixture
def mock_pricing():
    pricing = Mock()
    bill = Mock()
    bill.user = "user1"
    bill.total = 12.34

    pricing.make_bills.return_value = [bill]
    return pricing


def test_successful_write(mock_pricing: Mock):
    writer = Writer(mock_pricing)

    file_name = "test_output.csv"
    path = Path("test_folder")

    output_path = writer.write(path, file_name)
    content = output_path.read_text(encoding="utf-8")

    assert output_path.exists()
    assert content == "user1,12.34\n"

    output_path.unlink()


def test_already_existing_path(mock_pricing: Mock):
    writer = Writer(mock_pricing)

    date_to_save = [["some", "dummy", "data"]]
    file_name = "test_existing_file_name.csv"
    path = Path("test_folder")

    # create duplicate path before trying to write
    save_csv_file(path / file_name, date_to_save)
    output_path = writer.write(path, file_name)

    assert output_path != Path(path / file_name)

    output_path.unlink()
    (path / file_name).unlink()


def test_missing_csv_extension(mock_pricing: Mock):
    writer = Writer(mock_pricing)

    file_name = "test_missing_csv_extension"
    path = Path("test_folder")
    output_path = writer.write(path, file_name)

    assert output_path == path / f"{file_name}.csv"

    output_path.unlink()
