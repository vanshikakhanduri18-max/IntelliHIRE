from datetime import UTC, datetime, timedelta, timezone

import pytest

from app.pojo.base_pojo import UtcDateTime


def test_utc_date_time_reads_a_time_without_a_zone_as_utc():
    stored_value = datetime(2026, 1, 1, 9, 30)

    assert UtcDateTime().process_result_value(stored_value, None) == datetime(2026, 1, 1, 9, 30, tzinfo=UTC)


@pytest.mark.parametrize(
    "stored_value", [datetime(2026, 1, 1, 9, 30, tzinfo=timezone(timedelta(hours=5, minutes=30))), None]
)
def test_utc_date_time_keeps_a_time_with_a_zone_or_no_time_as_it_is(stored_value):
    assert UtcDateTime().process_result_value(stored_value, None) is stored_value
