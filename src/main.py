import argparse
from argparse import Namespace
from pathlib import Path
from loaders import Loader
from pricing import Pricing
from writer import Writer
import logging

"""
transit_billing_system

Main CLI entry point for calculating users' total transit journey fees.

Usage:
    python src/main.py <zones_file_path> <journey_data_path> <output_file_path>

Arguments:
    zones_file_path: Path to the CSV file with zone mapping (station, zone)
    journey_data_path: Path to the CSV file with journeys (user_id, station, direction, time)
    output_file_path: Path to the output CSV to write user fee totals

Features:
    - Calculates per-user fees based on zones and journey pairs
    - Applies missing pair penalty, daily and monthly capping
    - Writes results as a CSV file

Example:
    python src/main.py data/zone_map.csv data/journey_data.csv data/output.csv
"""


def main(args: Namespace):
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )

    logging.info(f"************* Billing app started. *************")

    root_path = Path(__file__).resolve().parent.parent
    data_path = root_path / "data"
    zone_map_path = Path(data_path / args.zones_file_path)
    journey_data_path = Path(data_path / args.journey_data_path)

    if not zone_map_path.exists:
        raise FileNotFoundError(
            f"File at path '{zone_map_path}' doesn't exist. Make sure the path exists."
        )
    if not journey_data_path:
        raise FileNotFoundError(
            f"File at path '{journey_data_path}' doesn't exist. Make sure the path exists."
        )

    logging.info(
        f"root path: {root_path}, output will be written in a dirrectory at: {data_path}"
    )

    loader = Loader()
    zone_maps = loader.load_station_zone_map(zone_map_path)
    journey_data = loader.load_journey_per_user(journey_data_path)

    writer = Writer(Pricing(journey_data, zone_maps))
    output_path = writer.write(data_path, args.output_file_path)

    logging.info(
        f"********** Billing is complete. Check a file at: {output_path} **********"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("zones_file_path")
    parser.add_argument("journey_data_path")
    parser.add_argument("output_file_path")
    args = parser.parse_args()
    main(args)
