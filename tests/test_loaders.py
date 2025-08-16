from pathlib import Path
from typing import List, Any
from loaders import Loader
from utils import save_csv_file
from schemas.journey_data import JourneyData
import pytest
from datetime import datetime, timezone
from pricing import Pricing

"""
Unit tests for loaders.

Uses pytest fixtures and temporary files for isolated testing.
"""


@pytest.fixture
def loader() -> Loader:
    return Loader()


@pytest.fixture
def csv_file(tmp_path):
    """Factory fixture to create and clean up csv files."""
    created_files = []

    def _make_csv(data_to_save: List[List[Any]], filename: str = "data.csv") -> Path:
        path = tmp_path / filename
        save_csv_file(path, data_to_save)
        created_files.append(path)
        return path

    yield _make_csv
    # Teardown: not strictly needed, tmp_path is auto-cleaned by pytest


def test_load_station_zone_map_successfully(loader: Loader, csv_file):
    data_to_save = [
        ["station", "zone"],
        ["camden", 1],
        ["acton", 8],
    ]
    path = csv_file(data_to_save, "test_zone_map.csv")
    assert loader.load_station_zone_map(path) == {"camden": 1, "acton": 8}


def test_normalising_station_zone_map(loader: Loader, csv_file):
    data_to_save = [
        ["station", "zone"],
        ["CamDEn", 1],
        ["actOn", 8],
    ]
    path = csv_file(data_to_save, "test_zone_map.csv")
    assert loader.load_station_zone_map(path) == {"camden": 1, "acton": 8}


@pytest.fixture
def timestamp():
    return datetime(2025, 4, 4, 9, 40, 0, tzinfo=timezone.utc)


def format_ts(dt):
    return dt.strftime(f"%Y-%m-%dT{dt.hour}:%M:%S")


@pytest.mark.parametrize(
    "row1,row2,expected1,expected2",
    [
        (
            ["user1", "camden", "IN"],
            ["user2", "acton", "OUT"],
            {"station": "camden", "direction": "IN"},
            {"station": "acton", "direction": "OUT"},
        ),
        (
            ["user1", "cAmden", "iN"],
            ["user2", "acTon", "OuT"],
            {"station": "camden", "direction": "IN"},
            {"station": "acton", "direction": "OUT"},
        ),
    ],
)
def test_journey_per_user(
    loader: Loader, csv_file, timestamp, row1, row2, expected1, expected2
):
    ts_string = format_ts(timestamp)
    data_to_save = [
        ["user_id", "station", "direction", "time"],
        [*row1, ts_string],
        [*row2, ts_string],
    ]
    path = csv_file(data_to_save, "test_journey_per_user.csv")
    journey_data = loader.load_journey_per_user(path)
    assert journey_data["user1"][0] == JourneyData(**expected1, timestamp=timestamp)
    assert journey_data["user2"][0] == JourneyData(**expected2, timestamp=timestamp)


def test_load_journey_per_user_empty_file(tmp_path):
    # Create an empty file
    path = tmp_path / "empty_journey.csv"
    path.write_text("")  # Empty file

    loader = Loader()
    with pytest.raises(ValueError):  # or StopIteration if that's raised
        loader.load_journey_per_user(path)


def test_load_station_zone_map_file_not_found():
    loader = Loader()
    path = Path("does_not_exist.csv")
    with pytest.raises(FileNotFoundError):
        loader.load_station_zone_map(path)


def test_load_journey_per_user_file_not_found():
    loader = Loader()
    path = Path("does_not_exist.csv")
    with pytest.raises(FileNotFoundError):
        loader.load_journey_per_user(path)


def test_load_station_zone_map_invalid_row(tmp_path):
    data = [["station", "zone"], ["foo", "not_an_int"]]
    path = tmp_path / "bad_zones.csv"
    save_csv_file(path, data)
    loader = Loader()
    with pytest.raises(ValueError):
        loader.load_station_zone_map(path)


def test_journey_with_unknown_station_in_zone_map(tmp_path):
    # Zone map doesn't include "unknown_station"
    zone_data = [["station", "zone"], ["camden", 1]]
    journey_data = [
        ["user_id", "station", "direction", "time"],
        ["user1", "unknown_station", "IN", "2022-04-04T9:40:00"],
        ["user1", "camden", "OUT", "2022-04-04T09:50:00"],
    ]
    zone_path = tmp_path / "zone_map.csv"
    journey_path = tmp_path / "journey.csv"

    save_csv_file(zone_path, zone_data)
    save_csv_file(journey_path, journey_data)

    loader = Loader()
    journey = loader.load_journey_per_user(journey_path)
    zones = loader.load_station_zone_map(zone_path)
    pricing = Pricing(journey, zones)
    with pytest.raises(KeyError):
        pricing.make_bills()
