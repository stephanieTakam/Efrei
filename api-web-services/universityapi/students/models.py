from django.db import models

# Create your models here.
class Student(models.Model):
    name = models.CharField(max_length=150)
    date_of_birth = models.DateField(null=True, blank=True)
    sexe = models.CharField(max_length=1, choices=[
        ("F", "Feminin"),
        ("M", "Masculin")
    ])