from typing import List, Literal
from schemas.journey_data import JourneyData
from schemas.billing_data import BillingData
from datetime import datetime, timezone, timedelta
from pricing import Pricing

"""
Unit tests for pricing.
"""

OXFORD_CIRCUS = "oxford circus"
EAILING = "eailing"
ELEPHANT_AND_CASTLE = "elephant & castle"
RICHMOND = "richmond"


def test_successful_billing():
    now = datetime.now(timezone.utc)
    future1 = now + timedelta(milliseconds=40)
    future2 = future1 + timedelta(days=2)
    future3 = future2 + timedelta(milliseconds=20)

    zone_map = {OXFORD_CIRCUS: 1, EAILING: 3, ELEPHANT_AND_CASTLE: 2, RICHMOND: 4}

    journey_data = {
        "user1": [
            JourneyData(station=OXFORD_CIRCUS, direction="IN", timestamp=now),
            JourneyData(station=EAILING, direction="OUT", timestamp=future1),
            JourneyData(station=ELEPHANT_AND_CASTLE, direction="IN", timestamp=future2),
            JourneyData(station=RICHMOND, direction="OUT", timestamp=future3),
        ]
    }
    pricing = Pricing(journey_data, zone_map)
    result = pricing.make_bills()

    assert result == [BillingData("user1", 6.1)]


def test_missing_journey_pairs():
    now = datetime.now(timezone.utc)
    future1 = now + timedelta(milliseconds=40)
    future2 = future1 + timedelta(days=2)

    zone_map = {OXFORD_CIRCUS: 1, EAILING: 3, ELEPHANT_AND_CASTLE: 2, RICHMOND: 4}

    journey_data = {
        "user1": [
            JourneyData(station=OXFORD_CIRCUS, direction="IN", timestamp=now),
            JourneyData(station=EAILING, direction="OUT", timestamp=future1),
            JourneyData(station=ELEPHANT_AND_CASTLE, direction="IN", timestamp=future2),
        ]
    }
    pricing = Pricing(journey_data, zone_map)
    result = pricing.make_bills()

    assert result == [BillingData("user1", 8.3)]


def test_overlapped_timestamps():
    now = datetime.now(timezone.utc)
    future1 = now + timedelta(milliseconds=40)
    future2 = future1 + timedelta(days=2)
    future3 = future2 + timedelta(milliseconds=20)

    zone_map = {OXFORD_CIRCUS: 1, EAILING: 3, ELEPHANT_AND_CASTLE: 2, RICHMOND: 4}

    journey_data = {
        "user1": [
            JourneyData(
                station=OXFORD_CIRCUS, direction="IN", timestamp=future1
            ),  # missing pair - 5
            JourneyData(
                station=EAILING, direction="OUT", timestamp=now
            ),  # missing pair - 5
            JourneyData(station=ELEPHANT_AND_CASTLE, direction="IN", timestamp=future2),
            JourneyData(
                station=RICHMOND, direction="OUT", timestamp=future3
            ),  # valid pair - 2 + 0.5(Zone 2) + 0.3(Zone 4)
        ]
    }
    pricing = Pricing(journey_data, zone_map)
    result = pricing.make_bills()

    assert result == [BillingData("user1", 12.8)]


def test_daily_price_cap():
    zone_map = {OXFORD_CIRCUS: 1, EAILING: 3, ELEPHANT_AND_CASTLE: 2, RICHMOND: 4}

    journey_data = {"user1": _generate_invalid_journeys(50, "day")}
    pricing = Pricing(journey_data, zone_map)
    result = pricing.make_bills()

    assert result == [BillingData("user1", 15.0)]


def test_monthly_price_cap():
    zone_map = {OXFORD_CIRCUS: 1, EAILING: 3, ELEPHANT_AND_CASTLE: 2, RICHMOND: 4}

    journey_data = {"user1": _generate_invalid_journeys(40, "month")}
    pricing = Pricing(journey_data, zone_map)
    result = pricing.make_bills()

    assert result == [BillingData("user1", 100.0)]


def _generate_invalid_journeys(
    counts: int, within: Literal["month", "day"]
) -> List[JourneyData]:
    journey_data = []
    ts = datetime(year=2025, month=1, day=1)
    delta = 0
    max_count = 0

    for _ in range(counts):
        if within == "month":
            journey = JourneyData(
                station=OXFORD_CIRCUS,
                direction="OUT",
                timestamp=ts + timedelta(days=delta, microseconds=1),
            )
            max_count += 1
            max_count %= 3
            if max_count == 0:
                delta += 1

        else:
            journey = JourneyData(
                station=OXFORD_CIRCUS,
                direction="OUT",
                timestamp=ts + timedelta(minutes=delta, microseconds=1),
            )
            delta += 1
        journey_data.append(journey)

    return journey_data
