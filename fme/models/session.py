from django.db import models
from fme.models.user import User
from django.db import connection
from fme.models.base import BaseModel

class Session(BaseModel):
    REMINDERS_CHOICES = [
        ('1 day before', '1 day before'),
        ('1 hour before', '1 hour before'), 
        ('30 minutes before', '30 minutes before')
    ]
    LOCATION_TYPES_CHOICES = [
        ('Google Meet', 'Google Meet'), ('Microsoft Teams', 'Microsoft Teams'), ('Zoom', 'Zoom')
    ]
    SESSION_TYPES_CHOICES = [('Meeting', 'Meeting'), ('Event', 'Event')]
    title = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()   
    date = models.DateField()
    all_day = models.BooleanField(default=False)
    location_type = models.CharField(max_length=50, choices=LOCATION_TYPES_CHOICES)
    meeting_link = models.URLField(blank=True)
    participants = models.TextField(blank=True)
    description = models.TextField(blank=True)
    session_type = models.CharField(max_length=20, choices=SESSION_TYPES_CHOICES, default='Meeting')
    reminder = models.CharField(max_length=50, choices=REMINDERS_CHOICES, default='30 minutes before')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.title

    def count_conflicting_sessions():
        query = """
        SELECT COUNT(*) as conflict_count
        FROM (
            SELECT DISTINCT s1.id
            FROM fme_session s1
            JOIN fme_session s2 ON s1.date = s2.date
            WHERE s1.id < s2.id
            AND s1.start_time < s2.end_time
            AND s1.end_time > s2.start_time
            AND s1.all_day = FALSE
            AND s2.all_day = FALSE
        ) as conflicting_sessions
        """
        with connection.cursor() as cursor:
            cursor.execute(query)
            result = cursor.fetchone()
            return result[0] if result else 0
