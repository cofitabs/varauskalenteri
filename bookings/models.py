from django.db import models
from django.conf import settings

from datetime import time

from django.db.models import UniqueConstraint
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Resource(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    time_window_start = models.TimeField(default=time(7, 0))
    time_window_end = models.TimeField(default=time(22, 0))
    booking_window_weeks = models.IntegerField(choices=((0, 0), (1, 1), (2, 2)), default=1)
    weekly_bookings_limit = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(20)])

    def __str__(self):
        return self.name

class Apartment(models.Model):
    apartment_code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.apartment_code

class Booking(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    apartment = models.ForeignKey(Apartment, on_delete=models.PROTECT)
    description = models.TextField(blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    start = models.DateTimeField()

    class Meta:
         constraints = [
                UniqueConstraint(fields=["resource", "start"], name="unique_booking")
            ]

    def __str__(self):
        return self.resource.name + " " + str(timezone.localtime(self.start))

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    apartment = models.ForeignKey(Apartment, on_delete=models.PROTECT)

    def __str__(self):
        return self.user.username + " " + self.apartment.apartment_code