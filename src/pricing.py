from typing import List, Dict, Tuple
from collections import defaultdict
from enum import Enum
from schemas.journey_data import JourneyData
from schemas.billing_data import BillingData
from datetime import datetime, timezone, date
import logging


class Direction(Enum):
    IN = 1
    OUT = 2


DAILY_CAP = 15.0
MONTHLY_CAP = 100.0


class Pricing:
    """
    Calculates billing fees for users' journeys based on zones, daily and monthly caps.

    Parameters
    ----------
    journey_data : Dict[str, List[JourneyData]]
        Journey data per user.
    zone_map : Dict[str, int]
        Mapping of normalized station names to zone numbers.

    Methods
    -------
    make_bills() -> List[BillingData]
        Computes total billing data for each user.
    """

    def __init__(
        self, journey_data: Dict[str, List[JourneyData]], zone_map: Dict[str, int]
    ):
        self._zone_prices = {1: 0.8, 2: 0.5, 3: 0.5, 4: 0.3, 5: 0.3, 6: 0.1}
        self._journeys = journey_data
        self._zone_map = zone_map
        self._billing_result = []
        self.logger = logging.getLogger(__name__)

    def make_bills(self) -> List[BillingData]:
        """
        Calculate total bill for each user.

        Returns
        -------
        List[BillingData]
            List of BillingData objects, one per user.
        """
        logging.info("Calculating total bill...")

        for user, journeys_for_user in self._journeys.items():
            i = 0
            journey_counts = len(journeys_for_user)
            valid_pairs = 0
            daily_fee: Dict[date, float] = defaultdict(float)
            monthly_fee: Dict[Tuple[int, int], float] = defaultdict(float)

            while i < journey_counts:

                journey = journeys_for_user[i]
                if i + 1 > journey_counts - 1:
                    self._calculate_fee_per_day(
                        daily_fee=daily_fee, journey=journey, fee=5.0, cap=DAILY_CAP
                    )
                    break

                # check (IN, OUT) pair for journey[i], journey[i+1]
                is_valid_journey = self._is_valid_journey_pair(i, journeys_for_user)

                if is_valid_journey:
                    # calculate zone fee it's a pair is valid
                    fee = self._calculate_zone_fee(i, journeys_for_user)
                    valid_pairs += 1
                    i += 2  # since i, i+1 is valid pair, move on to next pair - current pair: (i, i+1) , next pair: (i+2, i+3)
                else:
                    fee = 5.0
                    i += 1  # current pair (i, i+1) is not valid, so it's possible that (i+1, i+2) makes the valid pair

                self._calculate_fee_per_day(
                    daily_fee=daily_fee, journey=journey, fee=fee, cap=DAILY_CAP
                )

            # calculate monthly fee based on daily fee & total fee based on monthly fee
            self._calculate_fee_per_month(daily_fee, monthly_fee, MONTHLY_CAP)
            self._calculate_total_fee_for_user(user, monthly_fee)

        return self._billing_result

    def _calculate_fee_per_day(
        self, daily_fee: Dict[date, float], journey: JourneyData, fee: float, cap: float
    ) -> None:

        ts = journey.timestamp
        daily_key = ts.date()  # date(year, month, day)
        daily_fee[daily_key] = min(daily_fee[daily_key] + fee, cap)

    def _calculate_fee_per_month(
        self,
        daily_fee: Dict[date, float],
        monthly_fee: Dict[Tuple[int, int], float],
        cap: float,
    ) -> None:

        for timestamp, fee in daily_fee.items():
            monthly_key = (timestamp.year, timestamp.month)
            monthly_fee[monthly_key] = min(monthly_fee[monthly_key] + fee, cap)

    def _calculate_total_fee_for_user(
        self, user: str, monthly_fee: Dict[Tuple[int, int], float]
    ):

        total = 0.0
        for fee in monthly_fee.values():
            total += fee
        self._billing_result.append(BillingData(user=user, total=total))

    def _is_valid_journey_pair(
        self, i: int, journeys_for_user: List[JourneyData]
    ) -> bool:
        """
        Check the validity of a pair of journeys.

        Parameters
        ----------
        i : int
            Index in the journey list.
        journeys_for_user : List[JourneyData]
            List of JourneyData objects for one user.

        Returns
        -------
        bool
            True if a valid (IN, OUT, same day, non-overlapping) pair, else False.
        """

        last_timestamp = (
            journeys_for_user[i - 1].timestamp
            if i > 0
            else datetime.min.replace(tzinfo=timezone.utc)
        )
        journey = journeys_for_user[i]
        next_journey = journeys_for_user[i + 1]

        # check if the pair is valid (IN, OUT) pair.
        if (journey.direction, next_journey.direction) != (
            Direction.IN.name,
            Direction.OUT.name,
        ):
            return False
        else:
            # if they make (IN, OUT) pair, check if the journey pair completed on the same day
            if journey.timestamp.date() != next_journey.timestamp.date():
                return False
            # time can't be overlaped
            if (
                last_timestamp > journey.timestamp
                or journey.timestamp > next_journey.timestamp
            ):
                return False

        return True

    def _calculate_zone_fee(
        self, i: int, journeys_for_user: List[JourneyData]
    ) -> float:
        """
        Calculate the zone fee for a valid journey pair.

        Parameters
        ----------
        i : int
            Index in the journey list.
        journeys_for_user : List[JourneyData]
            List of JourneyData objects for one user.

        Returns
        -------
        float
            Calculated fee for the journey pair.

        Raises
        ------
        KeyError
            If the station is not found in the zone map.
        """

        # station -> zone -> fee for each journey
        in_journey_stn = journeys_for_user[i].station
        out_journey_stn = journeys_for_user[i + 1].station

        try:
            zone_in = self._zone_map[in_journey_stn]
            zone_out = self._zone_map[out_journey_stn]
            return 2.0 + self._zone_prices[zone_in] + self._zone_prices[zone_out]
        except KeyError as e:
            raise KeyError(f"Unknown key for zone map. Details: {e}")
