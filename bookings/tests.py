from datetime import date, datetime, timedelta, time

from django.test import TestCase
from django.utils import timezone

from .views import slot_state


class SlotStateTests(TestCase):
    tz = timezone.get_current_timezone()
    last_date = date(2026, 12, 13)
    now = datetime(2026, 12, 9, 12, 00, 0, tzinfo=tz)

    def test_unbooked_slot_in_future_is_free(self):
        future_datetime = datetime(
            2026, 12, 12, 17, 0, tzinfo=self.tz
        )
        state = slot_state(
            None,
            future_datetime,
            None,
            self.now,
            self.last_date
        )
        self.assertEqual(state, "free")

    def test_unbooked_slot_in_past_is_unavailable(self):
        past_datetime = datetime(
            2026, 12, 8, 17, 0, tzinfo=self.tz
        )
        state = slot_state(
            None,
            past_datetime,
            None,
            self.now,
            self.last_date
        )
        self.assertEqual(state, "unavailable")

    def test_unbooked_slot_after_last_date_is_unavailable(self):
        future_datetime = datetime.combine(
            self.last_date,
            time(17, 0),
            tzinfo=self.tz
        ) + timedelta(days=1)

        state = slot_state(
            None,
            future_datetime,
            None,
            self.now,
            self.last_date
        )
        self.assertEqual(state, "unavailable")

    def test_unbooked_slot_now_is_unavailable(self):
        state = slot_state(
            None,
            self.now,
            None,
            self.now,
            self.last_date
        )
        self.assertEqual(state, "unavailable")

    def test_unbooked_slot_last_day_is_free(self):
        last_day = datetime.combine(self.last_date, time(12, 0), tzinfo=self.tz)
        state = slot_state(
            None,
            last_day,
            None,
            self.now,
            self.last_date
        )
        self.assertEqual(state, "free")