from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [
    path("resources/", views.resources, name="resources"),
    path("resources/<int:pk>/", views.resource_week, name="resource_week"),
    path("signup/", views.signup, name="signup"),
]