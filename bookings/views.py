from datetime import time, date, datetime, timedelta
from datetime import timezone as dt_timezone

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.vary import vary_on_headers
from icalendar import Calendar, Event

from .forms import SignUpForm, BookingForm
from .models import Resource, monday_of_week, Booking, Profile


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


def slot_state(
        booking: Booking | None,
        start: datetime,
        user,
        now: datetime,
        last_date: date
) -> str:
    if booking is None:
        if now < start and start.date() <= last_date:
            return "free"
        return "unavailable"

    if booking.can_be_cancelled_by(user):
        return "own"
    if booking.is_own(user):
        return "own-past"
    return "booked"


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
def book(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    start = start_from_params(request.GET.get("date"), request.GET.get("hour"))
    # If user has no profile (admin for example)
    if not hasattr(request.user, "profile"):
        raise PermissionDenied

    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = Booking(
                resource=resource,
                apartment=request.user.profile.apartment,
                user=request.user,
                start=start,
                description=form.cleaned_data["description"]
            )
            try:
                booking.full_clean()
            except ValidationError as e:
                form.add_error(None, e.messages)
            else:
                booking.save()
                # redirect() can't add a query string, so build the path first
                url = reverse("bookings:resource_week", args=[resource.pk])
                # Return to the week of the new booking
                return redirect(f"{url}?week={start.date().isoformat()}")
    else:
        # if request.method == "GET":
        form = BookingForm()

    return render(
        request,
        "bookings/book.html",
        {
            "resource": resource,
            "start": start,
            "form": form
        }
    )


@login_required
@vary_on_headers("HX-Request")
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

    bookings = Booking.objects.filter(
        start__gte=week_start,
        start__lt=next_week_start,
        resource=resource,
    ).select_related("apartment")

    # Index bookings by start time for performance
    bookings_by_start = {booking.start: booking for booking in bookings}

    now = timezone.now()
    last_date = resource.last_bookable_date()

    # Make rows of bookings to show on the calendar table
    for hour in range(start_hour, end_hour):
        slots = []

        for day in days:
            start = datetime.combine(day, time(hour, 0), tzinfo=tz)
            booking = bookings_by_start.get(start)
            state = slot_state(booking, start, request.user, now, last_date)
            slots.append({"start": start, "booking": booking, "state": state})

        rows.append({"hour": hour, "slots": slots})

    # Show own bookings
    own_bookings = []

    if hasattr(request.user, "profile"):
        own_bookings = Booking.objects.filter(
            resource=resource,
            apartment_id=request.user.profile.apartment_id,
            start__gte=timezone.now()
        ).order_by("start")

    prev_week = monday - timedelta(weeks=1)
    next_week = monday + timedelta(weeks=1)

    context = {
        "resource": resource,
        "days": days,
        "rows": rows,
        "prev_week": prev_week,
        "next_week": next_week,
        "own_bookings": own_bookings
    }

    # htmx requests only need the calendar, not the whole page
    if request.headers.get("HX-Request"):
        return render(request, "bookings/week_calendar.html", context)

    return render(request, "bookings/resource_week.html", context)


@login_required
@require_POST
def cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    if not booking.can_be_cancelled_by(request.user):
        raise PermissionDenied

    resource_id = booking.resource_id
    day = timezone.localtime(booking.start).date()
    booking.delete()
    # redirect() can't add a query string, so build the path first
    url = reverse("bookings:resource_week", args=[resource_id])
    # Return to the week of the cancelled booking
    return redirect(f"{url}?week={day.isoformat()}")


@login_required
def booking_ics(request, pk: int):
    booking = get_object_or_404(Booking, pk=pk)

    if not booking.is_own(request.user):
        raise PermissionDenied

    calendar = Calendar()
    calendar.add("prodid", "-//Varauskalenteri//EN")
    calendar.add("version", "2.0")

    event = Event()
    event.add("uid", f"booking-{booking.pk}@varauskalenteri")
    event.add("dtstamp", timezone.now())
    dtstart = booking.start.astimezone(dt_timezone.utc)
    event.add("dtstart", dtstart)
    dtend = dtstart + timedelta(hours=1)
    event.add("dtend", dtend)
    event.add("summary", booking.resource.name)

    calendar.add_component(event)
    ical = calendar.to_ical()

    response = HttpResponse(ical, content_type="text/calendar; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="booking-{booking.pk}.ics"'
    return response


# Sources
# https://www.codecademy.com/article/what-is-dictionary-comprehension-in-python
# https://docs.djangoproject.com/en/6.1/topics/forms/validation
# https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/Django/Forms
# https://docs.python.org/3/library/datetime.html
