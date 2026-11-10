from django.contrib import admin

from .models import Resource, Booking, Profile, Apartment

# Register your models here.

admin.site.register(Resource)
admin.site.register(Booking)
admin.site.register(Profile)
admin.site.register(Apartment)