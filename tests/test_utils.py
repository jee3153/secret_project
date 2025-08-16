from utils import parse_timestamp, normalise_string
from datetime import datetime, timezone

"""
Unit tests for utils.
"""


def test_parse_timestamp():
    expected = datetime(
        year=2022, month=4, day=4, hour=9, minute=40, second=0, tzinfo=timezone.utc
    )
    assert parse_timestamp("2022-04-04T9:40:00") == expected


def test_normalise_string():
    assert normalise_string("iN", "upper") == "IN"
    assert normalise_string("oXfOrd cIrCus", "lower") == "oxford circus"
