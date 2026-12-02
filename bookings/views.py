from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.utils import timezone
from django.contrib.auth import login
from .models import Resource, monday_of_week, Booking, Profile
from django.shortcuts import render, get_object_or_404, redirect
from datetime import time, date, datetime, timedelta
from django.db import transaction
from .forms import SignUpForm


@login_required
def resources(request):
    all_resources = Resource.objects.all().order_by("name")
    return render(request, "bookings/resources.html", {"all_resources": all_resources})


def signup(request):
    if request.method == "POST":
        # Form filled with sent data
        form = SignUpForm(request.POST)
        if form.is_valid():
            # Use transaction in case saving is interrupted
            with transaction.atomic():
                # Creates a User row in db and saves the password as a hash
                user = form.save()
                apartment = form.cleaned_data["apartment"]
                Profile.objects.create(user=user, apartment=apartment)
                login(request, user)
                return redirect("bookings:resources")
    else:
        # if request.method == GET: show empty form
        form = SignUpForm()

    return render(request, "registration/signup.html", {"form": form})


def start_from_params(date_value: str | None, hour_value: str | None) -> datetime:
    if date_value is None or hour_value is None:
        raise Http404

    try:
        day = date.fromisoformat(date_value)
        hour = int(hour_value)
        start_time = time(hour)
    except ValueError:
        raise Http404

    tz = timezone.get_current_timezone()
    return datetime.combine(day, start_time, tzinfo=tz)


def monday_from_param(value: str | None) -> date:
    # If there is no parameter, return monday of current week
    if value is None:
        return monday_of_week(timezone.localdate())

    # Convert parameter to date
    try:
        day = date.fromisoformat(value)
    except ValueError:
        raise Http404

    return monday_of_week(day)


@login_required
def resource_week(request, pk: int):
    resource = get_object_or_404(Resource, pk=pk)
    monday = monday_from_param(request.GET.get("week"))
    days = [monday + timedelta(days=i) for i in range(7)]
    tz = timezone.get_current_timezone()
    rows = []

    start_hour = resource.time_window_start.hour
    end_hour = resource.time_window_end.hour

    week_start = datetime.combine(monday, time(0, 0), tzinfo=tz)
    next_week_start = datetime.combine(
        monday + timedelta(days=7),
        time(0, 0),
        tzinfo=tz
    )

    bookings = (Booking.objects.filter(
        start__gte=week_start,
        start__lt=next_week_start,
        resource=resource
    )
    .select_related("apartment"))

    # Index bookings by start time for performance
    bookings_by_start = {booking.start: booking for booking in bookings}

    # Make rows of bookings to show on the calendar table
    for hour in range(start_hour, end_hour):
        slots = []
        for day in days:
            start = datetime.combine(day, time(hour, 0), tzinfo=tz)
            slots.append({"start": start, "booking": bookings_by_start.get(start)})
        rows.append({"hour": hour, "slots": slots})

    prev_week = monday - timedelta(weeks=1)
    next_week = monday + timedelta(weeks=1)

    return render(request,
                  "bookings/resource_week.html",
                  {
                      "resource": resource,
                      "days": days,
                      "rows": rows,
                      "prev_week": prev_week,
                      "next_week": next_week
                  })


# Sources
# https://www.codecademy.com/article/what-is-dictionary-comprehension-in-python
# https://docs.djangoproject.com/en/6.1/topics/forms/validation
# https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Forms