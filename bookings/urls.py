from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "bookings"

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="bookings:resources"), name="home"),
    path("resources/", views.resources, name="resources"),
    path("resources/<int:pk>/", views.resource_week, name="resource_week"),
    path("signup/", views.signup, name="signup"),
    path("resources/<int:pk>/book/", views.book, name="book"),
    path("bookings/<int:pk>/cancel/", views.cancel, name="cancel"),
    path("bookings/<int:pk>/ics/", views.booking_ics, name="booking_ics"),
]