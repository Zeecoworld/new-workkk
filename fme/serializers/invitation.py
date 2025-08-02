from rest_framework import serializers
from fme.models.invitation import Invitation
from fme.serializers.base import BaseSerializer
from fme.serializers.authentication import UserSerializer

class AcceptInviteAndSetPasswordSerializer(BaseSerializer):
    token = serializers.UUIDField()
    password = serializers.CharField(max_length=100)
    confirm_password = serializers.CharField(max_length=100)

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError('Password mismatched')
        return attrs

class RejectInviteSerializer(BaseSerializer):
    token = serializers.UUIDField()

class InvitationSerializer(serializers.ModelSerializer):
    status = serializers.CharField(source='get_status_display')
    role = serializers.CharField(source='get_role_display')
    invited_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Invitation
        fields = [ 'email', 'expires_at', 'role', 'status', 'invited_by']
