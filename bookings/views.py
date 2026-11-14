from .models import Resource
from django.shortcuts import render, get_object_or_404

# Create your views here.
def resources(request):
    all_resources = Resource.objects.all().order_by("name")
    return render(request, "bookings/resources.html", {"all_resources": all_resources})

def resource_week(request, pk: int):
    resource = get_object_or_404(Resource, pk=pk)
    return render(request, "bookings/resource_week.html", {"resource": resource})