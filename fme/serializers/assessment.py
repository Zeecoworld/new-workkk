from rest_framework import serializers
from fme.serializers.base import BaseSerializer
from fme.models.assessment import PreAssessmentBatch

class CreatePreAssessmentBatchSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=100)
    input_name = serializers.CharField(max_length=100)
    date = serializers.DateField()
    time = serializers.TimeField()
    behavioural_questions_per_learner = serializers.IntegerField(min_value=0)
    skill_assessment_questions_per_learner = serializers.IntegerField(min_value=0)
    status = serializers.CharField(max_length=50)
    beginner_score_from = serializers.FloatField()
    beginner_score_to = serializers.FloatField()
    intermediate_score_from = serializers.FloatField()
    intermediate_score_to = serializers.FloatField()
    advance_score_from = serializers.FloatField()
    advance_score_to = serializers.FloatField()


class PreAssessmentBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreAssessmentBatch
        fields = [
            'title', 'input_name', 'date', 'time', 'behavioural_questions_per_learner', 
            'skill_assessment_questions_per_learner', 'status', 'beginner_score_from', 'beginner_score_to',
            'intermediate_score_from', 'intermediate_score_to', 'advance_score_from', 'advance_score_to',  #'created_by',
        ]
 
class PreAssesmentParamSerializer(BaseSerializer):
    pre_assessment_id = serializers.UUIDField()
