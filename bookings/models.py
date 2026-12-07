from datetime import date, time, timedelta, datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import UniqueConstraint
from django.utils import timezone
from django.utils.translation import gettext as _


def monday_of_week(day: date) -> date:
    weekday = day.weekday()
    return day - timedelta(days=weekday)


class Resource(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    time_window_start = models.TimeField(default=time(7, 0))
    time_window_end = models.TimeField(default=time(22, 0))
    booking_window_weeks = models.IntegerField(choices=[(i, i) for i in range(9)], default=1)
    weekly_bookings_limit = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(20)])

    def clean(self) -> None:
        super().clean()

        # Check that the time window fields exist
        if not (self.time_window_start and self.time_window_end):
            return

        # Rule 1: Time window start is earlier than time window end
        if self.time_window_start >= self.time_window_end:
            raise ValidationError({"time_window_start": _("The start time must come before the end time.")})

        # Rule 2: Time window start must be on the hour
        if self.time_window_start.minute != 0 or self.time_window_start.second != 0:
            raise ValidationError({"time_window_start": _("Minutes and seconds of the start time must be 00.")})

        # Rule 3: Time window end must be on the hour
        if self.time_window_end.minute != 0 or self.time_window_end.second != 0:
            raise ValidationError({"time_window_end": _("Minutes and seconds of the end time must be 00.")})

    def last_bookable_date(self) -> date:
        monday = monday_of_week(timezone.localdate())
        return monday + timedelta(weeks=self.booking_window_weeks, days=6)

    def __str__(self) -> str:
        return self.name


class Apartment(models.Model):
    apartment_code = models.CharField(max_length=10, unique=True)

    def __str__(self) -> str:
        return self.apartment_code


class Booking(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    apartment = models.ForeignKey(Apartment, on_delete=models.PROTECT)
    description = models.TextField(blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    start = models.DateTimeField()

    class Meta:
        constraints = [
            # Prevents double booking
            UniqueConstraint(fields=["resource", "start"], name="unique_booking")
        ]

    def clean(self) -> None:
        super().clean()

        # Check that the start time, resource and apartment fields exist
        if not (self.start and self.resource_id and self.apartment_id):
            return

        # Convert self.start to local time
        local_start = timezone.localtime(self.start)

        # Rule 1: start time is on the hour
        if local_start.minute != 0 or local_start.second != 0:
            raise ValidationError({"start": _("Minutes and seconds of the start time must be 00.")})

        # Rule 2: start time is in the future
        if local_start < timezone.now():
            raise ValidationError({"start": _("The start time must be in the future.")})

        # Rule 3: the booking hits the time window in local time
        if (local_start.hour < self.resource.time_window_start.hour or
                local_start.hour >= self.resource.time_window_end.hour):
            raise ValidationError({
                "start": _(
                    "Bookings for %(resource)s are possible between %(start)s and %(end)s."
                ) % {
                    "resource": self.resource.name,
                    "start": f"{self.resource.time_window_start:%H:%M}",
                    "end": f"{self.resource.time_window_end:%H:%M}",
                }
            })

        # Rule 4: the booking is inside the booking window in weeks
        last_possible_date = self.resource.last_bookable_date()
        if local_start.date() > last_possible_date:
            raise ValidationError({
                "start": _("Bookings can be made until %(date)s.") % {
                    "date": f"{last_possible_date:%d.%m.%Y}",
                }
            })

        # Rule 5: An apartment cannot have more bookings for a resource than the weekly limit
        booking_week_monday = monday_of_week(local_start.date())

        tz = timezone.get_current_timezone()
        booking_week_start = datetime.combine(
            booking_week_monday,
            time(0, 0),
            tzinfo=tz
        )
        next_week_start = datetime.combine(
            booking_week_monday + timedelta(days=7),
            time(0, 0),
            tzinfo=tz
        )
        bookings_this_week = (Booking.objects.filter(
            start__gte=booking_week_start,
            start__lt=next_week_start,
            resource_id=self.resource_id,
            apartment_id=self.apartment_id
        )
        .exclude(pk=self.pk)
        .count())

        if bookings_this_week >= self.resource.weekly_bookings_limit:
            raise ValidationError({
                "start": _(
                    "Apartment already has %(limit)s bookings for %(resource)s in week %(week)s."
                ) % {
                    "limit": self.resource.weekly_bookings_limit,
                    "resource": self.resource.name,
                    "week": booking_week_monday.isocalendar().week,
                }
            })

    def can_be_cancelled_by(self, user) -> bool:
        return self.is_own(user) and self.start > timezone.now()

    def is_own(self, user) -> bool:
        if not hasattr(user, "profile"):
            return False
        # Use apartment_id instead of apartment to avoid an extra db query
        return user.profile.apartment_id == self.apartment_id

    def __str__(self) -> str:
        return f"{self.resource.name} {timezone.localtime(self.start):%d.%m.%Y %H:%M}"


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    apartment = models.ForeignKey(Apartment, on_delete=models.PROTECT)

    def __str__(self) -> str:
        return self.user.username + " " + self.apartment.apartment_code


class HousingCompany(models.Model):
    name = models.CharField(max_length=100, unique=True)
    invitation_code = models.CharField(max_length=10)

    class Meta:
        verbose_name_plural = "housing companies"

    def __str__(self) -> str:
        return self.name


# sources:
# https://www.javaguides.net/2024/12/python-datetime-combine-function.html
# https://docs.djangoproject.com/en/6.1/topics/i18n/timezones/
# https://www.w3resource.com/python-exercises/date-time-exercise/python-date-time-exercise-13.php

