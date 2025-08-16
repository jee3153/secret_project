import csv
from pathlib import Path
import logging
from pricing import Pricing
import uuid
import re


class Writer:
    """
    Writes user billing results to a CSV file.

    Parameters
    ----------
    pricing : Pricing
        Pricing object with computed billing results.

    Methods
    -------
    write(path: Path, file_name: str) -> Path
        Writes the billing output to the specified directory and file.
    """

    def __init__(self, pricing: Pricing):
        self._pricing = pricing
        self.logger = logging.getLogger(__name__)

    def write(self, path: Path, file_name: str) -> Path:
        """
        Create the billing result as a CSV file at the given path.

        Parameters
        ----------
        path : Path
            Directory in which to write the output file.
        file_name : str
            Desired filename for the output CSV. '.csv' is appended if missing.

        Returns
        -------
        Path
            Path to the created CSV file.

        Notes
        -----
        - If the file already exists, a random filename is generated.
        """

        self.logger.debug("started writing output")

        # match .csv with file_name, if nothing was matched, add .csv extension
        csv_extension = re.findall(r".*\.csv$", file_name)
        if not csv_extension:
            file_name += ".csv"
            self.logger.info(
                f"csv extension was missing in file name: {file_name}, added csv extension."
            )

        # If file path already exists, generate random name
        outcome_path = path / file_name
        if outcome_path.exists():
            outcome_path = path / f"{uuid.uuid4()}.csv"
            self.logger.info(
                f"The file '{path / file_name}' already exists, creating file to random name: {outcome_path}"
            )

        # convert billng data to list of user and total fee to process each list as a row
        bills = [
            [bill.user, f"{bill.total:.2f}"] for bill in self._pricing.make_bills()
        ]

        # if path doesn't exist, mkdir
        path.mkdir(parents=True, exist_ok=True)

        with open(outcome_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerows(bills)

        return outcome_path
