from fme.models.user import  User
from rest_framework import serializers
from fme.models.facilitator import FacilitatorProfile
from fme.serializers.authentication import UserSerializer
from fme.serializers.authentication import BaseUserSerializer

class CreateFacilitatorInvitationSerializer(BaseUserSerializer):
    specialization = serializers.CharField(max_length=100)
    years_of_experience = serializers.IntegerField()
    highest_qualification = serializers.CharField(max_length=100)
    institution = serializers.CharField(max_length=100)
    areas_of_expertise = serializers.CharField(max_length=100)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        return {
            'user':{
                'first_name':data['first_name'],
                'last_name':data['last_name'],
                'email':data['email'],
                'phone_number':data['phone_number'],
                'role':User.Role.FACILITATOR,
                'is_active': True
            },
            'profile':{
                'institution':data['institution'],
                'specialization':data['specialization'],
                'areas_of_expertise':data['areas_of_expertise'],
                'years_of_experience':data['years_of_experience'],
                'highest_qualification':data['highest_qualification']
            }
        }

class FacilitatorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    # rating = serializers.DecimalField(max_digits=3, decimal_places=1, read_only=True)
    
    class Meta:
        model = FacilitatorProfile
        fields = [
            'user', 'specialization', 'years_of_experience',
            'highest_qualification', 'institution', 'areas_of_expertise',
            'students_count', 'completed_sessions', 'rating'
        ]
        read_only_fields = ['students_count', 'completed_sessions', 'rating']
