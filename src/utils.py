from datetime import datetime, timezone
from typing import List, Any
from typing import Literal
from pathlib import Path
import csv


def parse_timestamp(ts: str) -> datetime:
    """
    Parse a timestamp string into a timezone-aware UTC datetime object.

    Parameters
    ----------
    ts : str
        Timestamp in format 'YYYY-MM-DDTHH:MM:SS'.

    Returns
    -------
    datetime
        Parsed datetime object in UTC.

    Raises
    ------
    ValueError
        If the timestamp string is invalid.
    """
    # Ensure leading zero on hour
    parts = ts.split("T")
    date_part = parts[0]
    time_part = parts[1]
    # Pad hour if needed
    if len(time_part.split(":")[0]) == 1:
        time_part = "0" + time_part
    # Add 'Z' if missing
    if not time_part.endswith("Z"):
        time_part += "Z"
    ts = date_part + "T" + time_part
    # Now parse
    dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return dt


def normalise_string(string: str, case: Literal["upper", "lower"] = "lower") -> str:
    """
    Normalize a string by stripping whitespace and converting case.

    Parameters
    ----------
    string : str
        The input string.
    case : {'upper', 'lower'}, default='lower'
        Desired case for the output.

    Returns
    -------
    str
        Normalized string.
    """
    output = string.strip()
    if case == "upper":
        return output.upper()
    return output.lower()


def save_csv_file(file_path: Path, data_to_save: List[List[Any]]) -> None:
    """
    Write a list of rows to a CSV file.

    Parameters
    ----------
    file_path : Path
        Path to the file to write.
    data_to_save : List[List[Any]]
        Data to be written, each row as a list.
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(data_to_save)
