
from rest_framework import serializers
from fme.models.skill_area import SkillArea
from fme.serializers.base import BaseSerializer


# class CreateSkillAreaSerializer(BaseSerializer):pass

class SkillAreaSerializer(serializers.ModelSerializer):

    class Meta:
        model = SkillArea
        # write_only_fields = ['created_by']
        fields = [
            'id', 'name', 'description', 'status', 'target_audience', 'performance', 'enrollment',  
            'beginner_modules', 'intermediate_modules', 'advanced_modules', 'created_at', 'updated_at' #'created_by',
        ]

    def create(self, validated_data):
        user = self.context.get('user')
        return SkillArea.objects.create(**validated_data, created_by=user)
