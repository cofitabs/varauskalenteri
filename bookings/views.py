from .models import Resource
from django.shortcuts import render

# Create your views here.
def resources(request):
    all_resources = Resource.objects.all().order_by("name")
    return render(request, "bookings/resources.html", {"all_resources": all_resources})

