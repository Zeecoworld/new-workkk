from django.db import models
from fme.models.user import User
from fme.models.base import BaseModel
from django.db import IntegrityError, transaction

class PreAssessmentBatch(BaseModel):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        INACTIVE = 'INACTIVE', 'Inactive'
        
    title = models.CharField(max_length=200)
    input_name = models.CharField(max_length=100)
    date = models.DateField()
    time = models.TimeField()
    behavioural_questions_per_learner = models.PositiveIntegerField()
    skill_assessment_questions_per_learner = models.PositiveIntegerField()
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.INACTIVE)
    beginner_score_from = models.FloatField()
    beginner_score_to = models.FloatField()
    intermediate_score_from = models.FloatField()
    intermediate_score_to = models.FloatField()
    advance_score_from = models.FloatField()
    advance_score_to = models.FloatField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pre_assessments')

    def __str__(self):
        return self.title

    @classmethod
    def set_active_pre_assessment(cls, pre_assessement_id):     
        pre_assessment, err_msg = (None, None)
        try:
            pre_assessment = cls.objects.filter(pk=pre_assessement_id).first()
            with transaction.atomic():
                if pre_assessment:
                    if pre_assessment.status != cls.Status.ACTIVE:
                        cls.objects.exclude(pk=pre_assessement_id).update(status=cls.Status.INACTIVE)
                        pre_assessment.status = cls.Status.ACTIVE
                        pre_assessment.save()
                    else: err_msg = 'Pre assessment is already active'
        except IntegrityError:
            print('An IntegrityError occured while updating pre assessment')
        except Exception as e:
            print('An error occur while trying to update pre assessment: reason', e)        
        return pre_assessment, err_msg
