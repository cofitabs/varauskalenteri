from django.db import models
from django.conf import settings

class Resource(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Booking(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    start = models.DateTimeField()
    end = models.DateTimeField()

    def __str__(self):
        return self.resource.name + " " + str(self.start)

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    apartment = models.CharField(max_length=10)

    def __str__(self):
        return self.user.username + " " + self.apartment
