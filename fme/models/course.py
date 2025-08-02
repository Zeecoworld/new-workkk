# from django.db import models
# from fme.models.base import BaseModel

# class CourseMapping(BaseModel):
#     STATUS_CHOICES = [
#         ('mapped', 'Mapped'),
#         ('unmapped', 'Unmapped'),
#     ]
    
#     COMPLETION_CHOICES = [
#         ('required', 'Required'),
#         ('optional', 'Optional'),
#     ]
    
#     LEVEL_CHOICES = [
#         ('beginner', 'Beginner'),
#         ('intermediate', 'Intermediate'),
#         ('advanced', 'Advanced'),
#     ]

#     coursera_id = models.CharField(max_length=50, unique=True, null=True)
#     level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unmapped')
#     required_for_completion = models.CharField(max_length=20, choices=COMPLETION_CHOICES, default='required')
#     progress_weight = models.DecimalField(max_digits=5, decimal_places=2, default=10.0)
#     mapped_at = models.DateTimeField(auto_now_add=True)
#     last_sync = models.DateTimeField(auto_now=True)
    
    # class Meta:
    #     unique_together = ['course', 'learning_track', 'module']
    
    # def __str__(self):
    #     return f"{self.course.title} -> {self.learning_track.name}"

# course = models.ForeignKey(Course, on_delete=models.CASCADE)
# learning_track = models.ForeignKey(LearningTrack, on_delete=models.CASCADE)
# module = models.ForeignKey(Module, on_delete=models.CASCADE, blank=True, null=True)

# learning_part = 
# skill_area = 


# certification_required
# duration_in_week
# level -> may be map to skill area level -> there is level in form
# map_track -> should be skill area title I think

# How does module selection work, I saw multiple in course detail
