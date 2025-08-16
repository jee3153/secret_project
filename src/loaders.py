from pathlib import Path
import csv
from collections import defaultdict
from typing import List, Dict
from utils import parse_timestamp, normalise_string
from schemas.journey_data import JourneyData
import logging


class Loader:
    """
    Loads and validates zone and journey data from CSV files.
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def load_station_zone_map(self, path: Path) -> Dict[str, int]:
        """
        Load a CSV file mapping stations to zones.

        Parameters
        ----------
        path : Path
            Path to the CSV file containing 'station' and 'zone' columns.

        Returns
        -------
        Dict[str, int]
            Dictionary mapping station names (normalized) to zone numbers.

        Raises
        ------
        ValueError
            If CSV headers are invalid or data is missing.
        """
        expected_headers = ["station", "zone"]
        self.logger.info(f"Reading zone map file at '{path}'...")
        zone_map = {}

        with open(path, newline="") as csvfile:
            reader = csv.reader(csvfile)
            headers = next(reader, None)

            # read the first row of csv file and check validity
            if headers is None or [h.lower() for h in headers] != expected_headers:
                raise ValueError(
                    f"Invalid CSV headers for station zone map: {headers}. Expected {expected_headers}"
                )

            for row in reader:
                try:
                    zone_map[normalise_string(row[0])] = int(row[1])
                except (IndexError, ValueError):
                    raise ValueError(f"Invalid row in station zone map: {row}")

        return zone_map

    def load_journey_per_user(self, path: Path) -> Dict[str, List[JourneyData]]:
        """
        Load a CSV file mapping stations to zones.

        Parameters
        ----------
        path : Path
            Path to the CSV file containing 'user_id', 'station', 'direction', and 'time' columns.

        Returns
        -------
        Dict[str, List[JourneyData]]
            Dictionary mapping user to their journey list.

        Raises
        ------
        ValueError
            If CSV headers are invalid, data is missing or invalid value.
        """

        expected_headers = ["user_id", "station", "direction", "time"]
        self.logger.info(f"Reading journey data file at '{path}'...")
        journey = defaultdict(list)

        with open(path, newline="") as csvfile:
            reader = csv.reader(csvfile)
            headers = next(reader, None)

            # read the first row of csv file and check validity
            if headers is None or [h.lower() for h in headers] != expected_headers:
                raise ValueError(
                    f"Invalid CSV headers for journey data: {headers}. Expected {expected_headers}"
                )

            for row in reader:
                try:
                    user_id = row[0]
                    station = normalise_string(row[1])
                    direction = normalise_string(row[2], "upper")
                    if direction not in ("IN", "OUT"):
                        raise ValueError(
                            f"Invalid value for direction: {direction} should be either 'IN' or 'OUT'."
                        )

                    timestamp = parse_timestamp(row[3])
                    journey[user_id].append(
                        JourneyData(
                            station=station, direction=direction, timestamp=timestamp
                        )
                    )
                except (IndexError, ValueError) as e:
                    raise ValueError(f"Invalid row in journey data: {row}, error: {e}")

        return journey
