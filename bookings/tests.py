from datetime import date, datetime, timedelta, time
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .views import slot_state
from .models import Resource, Apartment, Profile, Booking

NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.get_current_timezone())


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


@mock.patch("django.utils.timezone.now", return_value=NOW)
class BookingCleanTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.resource = Resource.objects.create(name="Sauna")
        cls.resource2 = Resource.objects.create(name="Laundry")
        cls.apartment = Apartment.objects.create(apartment_code="A 22")
        cls.apartment2 = Apartment.objects.create(apartment_code="B 10")
        cls.user = get_user_model().objects.create_user(username="user")

    def make_booking(self, start: datetime, resource=None, apartment=None) -> Booking:
        if apartment is None:
            apartment = self.apartment

        if resource is None:
            resource = self.resource

        return Booking(
            resource=resource,
            apartment=apartment,
            user=self.user,
            start=start,
        )

    def test_basic_booking_is_allowed(self, mock_now):
        dt = datetime(2026, 12, 10, hour=10, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_booking_not_on_the_hour_is_rejected(self, mock_now):
        dt = datetime(2026, 12, 10, hour=10, minute=30, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_in_the_past_is_rejected(self, mock_now):
        dt = datetime(2026, 12, 8, hour=10, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_before_time_window_is_rejected(self, mock_now):
        dt = datetime(2026, 12, 10, hour=6, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_starting_at_end_of_window_is_rejected(self, mock_now):
        dt = datetime(2026, 12, 10, hour=22, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_in_last_slot_of_window_is_allowed(self, mock_now):
        dt = datetime(2026, 12, 10, hour=21, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_booking_after_horizon_is_rejected(self, mock_now):
        dt = datetime(2026, 12, 21, hour=10, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_on_last_bookable_day_is_allowed(self, mock_now):
        dt = datetime(2026, 12, 20, hour=10, minute=00, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_booking_over_booking_limit_is_rejected(self, mock_now):
        for hour in (10, 11, 12):
            dt = datetime(2026, 12, 7, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt).save()

        dt = datetime(2026, 12, 10, hour=12, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_booking_just_under_booking_limit_is_allowed(self, mock_now):
        for hour in (10, 11):
            dt = datetime(2026, 12, 7, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt).save()

        dt = datetime(2026, 12, 10, hour=12, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_last_week_bookings_do_not_count_in_limit(self, mock_now):
        for hour in (10, 11, 12):
            dt = datetime(2026, 12, 4, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt).save()

        dt = datetime(2026, 12, 10, hour=12, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_next_week_bookings_do_not_count_in_limit(self, mock_now):
        for hour in (10, 11, 12):
            dt = datetime(2026, 12, 14, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt).save()

        dt = datetime(2026, 12, 10, hour=12, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_other_apartments_bookings_do_not_affect_limit(self, mock_now):
        for hour in (10, 11, 12):
            dt = datetime(2026, 12, 10, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt, apartment=self.apartment2).save()

        dt = datetime(2026, 12, 10, hour=13, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

    def test_other_resources_bookings_do_not_affect_limit(self, mock_now):
        for hour in (10, 11, 12):
            dt = datetime(2026, 12, 10, hour=hour, tzinfo=NOW.tzinfo)
            self.make_booking(dt, resource=self.resource2).save()

        dt = datetime(2026, 12, 10, hour=13, tzinfo=NOW.tzinfo)
        booking = self.make_booking(dt)
        booking.clean()

class ViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.resource = Resource.objects.create(name="resource")

        cls.apartment1 = Apartment.objects.create(apartment_code="A 1")
        cls.resident1 = get_user_model().objects.create_user(username="resident1")
        Profile.objects.create(user=cls.resident1, apartment=cls.apartment1)

        cls.apartment2 = Apartment.objects.create(apartment_code="B 2")
        cls.resident2 = get_user_model().objects.create_user(username="resident2")
        Profile.objects.create(user=cls.resident2, apartment=cls.apartment2)

        cls.booking = Booking.objects.create(
            start=timezone.now() + timedelta(days=1),
            apartment=cls.apartment1,
            resource=cls.resource,
            user=cls.resident1
        )

    def test_anonymous_user_is_redirected_to_login(self):
        url = reverse("bookings:resource_week", args=[self.resource.pk])
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_other_residents_booking_cannot_be_cancelled(self):
        self.client.force_login(self.resident2)
        url = reverse("bookings:cancel", args=[self.booking.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_htmx_request_gets_a_partial(self):
        self.client.force_login(self.resident1)
        url = reverse("bookings:resource_week", args=[self.resource.pk])
        response = self.client.get(url, headers={"HX-Request": "true"})
        self.assertTemplateNotUsed(response, "bookings/resource_week.html")
        self.assertTemplateUsed(response, "bookings/week_calendar.html")
        self.assertIn("HX-Request", response["Vary"])
