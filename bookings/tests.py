from datetime import date, datetime, timedelta, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .views import slot_state
from .models import Resource, Apartment, Profile, Booking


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


class SlotStateBookingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.resource = Resource.objects.create(name="Sauna")

        cls.apartment_own = Apartment.objects.create(apartment_code="A 22")
        cls.apartment_other = Apartment.objects.create(apartment_code="B 10")

        cls.resident1 = get_user_model().objects.create_user(username="resident1")
        Profile.objects.create(user=cls.resident1, apartment=cls.apartment_own)

        cls.resident2 = get_user_model().objects.create_user(username="resident2")
        Profile.objects.create(user=cls.resident2, apartment=cls.apartment_other)

        cls.user_without_profile = get_user_model().objects.create_user(username="no_profile")

        cls.now = timezone.now()

        # Sauna booked by own apartment for tomorrow
        cls.own_future = Booking.objects.create(
            resource=cls.resource,
            apartment=cls.apartment_own,
            user=cls.resident1,
            start=cls.now + timedelta(days=1)
        )
        # Sauna booked by own apartment for yesterday
        cls.own_past = Booking.objects.create(
            resource=cls.resource,
            apartment=cls.apartment_own,
            user=cls.resident1,
            start=cls.now - timedelta(days=1)
        )
        # Sauna booked by other apartment in two days
        cls.other_future = Booking.objects.create(
            resource=cls.resource,
            apartment=cls.apartment_other,
            user=cls.resident2,
            start=cls.now + timedelta(days=2)
        )

    def test_future_own_slot_is_own(self):
        state = slot_state(
            booking=self.own_future,
            start=self.own_future.start,
            user=self.resident1,
            now=self.now,
            last_date=self.now.date()
        )
        self.assertEqual(state, "own")

    def test_own_past_slot_is_own_past(self):
        state = slot_state(
            booking=self.own_past,
            start=self.own_past.start,
            user=self.resident1,
            now=self.now,
            last_date=self.now.date()
        )
        self.assertEqual(state, "own-past")

    def test_other_future_slot_is_booked(self):
        state = slot_state(
            booking=self.other_future,
            start=self.other_future.start,
            user=self.resident1,
            now=self.now,
            last_date=self.now.date()
        )
        self.assertEqual(state, "booked")

    def test_user_without_profile_sees_booking_as_booked(self):
        state = slot_state(
            booking=self.own_future,
            start=self.own_future.start,
            user=self.user_without_profile,
            now=self.now,
            last_date=self.now.date()
        )
        self.assertEqual(state, "booked")