from django.utils import timezone

from .models import Resource, monday_of_week
from django.shortcuts import render, get_object_or_404
from datetime import time, datetime, timedelta

# Create your views here.
def resources(request):
    all_resources = Resource.objects.all().order_by("name")
    return render(request, "bookings/resources.html", {"all_resources": all_resources})


def resource_week(request, pk: int):
    resource = get_object_or_404(Resource, pk=pk)
    monday = monday_of_week(timezone.localdate())
    days = [monday + timedelta(days=i) for i in range(7)]
    tz = timezone.get_current_timezone()
    rows = []
    start_hour = resource.time_window_start.hour
    end_hour = resource.time_window_end.hour

    for hour in range(start_hour, end_hour):
        slots = [datetime.combine(day, time(hour), tzinfo=tz) for day in days]
        rows.append({"hour": hour, "slots": slots})

    return render(request,
                  "bookings/resource_week.html",
                  {"resource": resource, "days": days, "rows": rows})