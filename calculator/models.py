from django.db import models
from django.contrib.auth.models import User

class CarbonData(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    travel_km = models.FloatField()
    energy_kwh = models.FloatField()
    diet_type = models.CharField(max_length=50)
    carbon_result = models.FloatField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.carbon_result} kg CO2"
