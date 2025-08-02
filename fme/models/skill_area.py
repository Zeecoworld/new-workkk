from django.db import models
from fme.models.user import User
from fme.models.base import BaseModel

class SkillArea(BaseModel):
    STATUS_CHOICES = [('Draft', 'Draft'), ('Active', 'Active'), ('Archived', 'Archived'), ('Disable', 'Disable')]
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    description = models.TextField()
    beginner_modules = models.JSONField(default=list)
    intermediate_modules = models.JSONField(default=list)
    advanced_modules = models.JSONField(default=list)
    performance = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)  # e.g., 78.00%
    enrollment = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.name
