import re
from fme.models.user import User
from rest_framework import serializers
from fme.serializers.base import BaseSerializer
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

class BaseUserSerializer(BaseSerializer):
    email = serializers.EmailField()
    last_name = serializers.CharField(max_length=100)
    first_name = serializers.CharField(max_length=100)
    phone_number = serializers.CharField(max_length=100)

    def validate_phone_number(self, value):
        rule = re.compile(r'(^[+0-9]{1,3})*([0-9]{10,11}$)')
        if not rule.search(value):
            raise serializers.ValidationError("Invalid phone number supplied")
        return value

class UserStatusSerializer(BaseSerializer):
    user_id = serializers.UUIDField()
    status = serializers.ChoiceField(choices=User.Status.choices)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data.pop('user_id')
        if data['status'] == User.Status.DISABLED:
            data['is_active'] = False
        return data

class AuthenticateSerialize(BaseSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=100)


class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source='get_role_display')
    status = serializers.CharField(source='get_status_display')
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'phone_number',
            'last_active', 'role', 'status'
        ]
        read_only_fields = ['last_active']
        # extra_kwargs = {
        #     'password': {'write_only': True},
        #     'username': {'write_only': True},
        #     'is_active': {'write_only': True}
        # }


# from django.utils.encoding import force_bytes
# from django.contrib.auth import get_user_model
# from django.core.mail import send_mail
# from rest_framework import serializers, status
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny
# from django.conf import settings


# Token generator for password reset
class TokenGenerator(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{timestamp}{user.is_active}"

account_activation_token = TokenGenerator()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("No user is associated with this email address")
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    new_password = serializers.CharField(write_only=True, min_length=8)
    token = serializers.CharField()
    uidb64 = serializers.CharField()

    def validate(self, data):
        try:
            uid = urlsafe_base64_decode(data['uidb64']).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError("Invalid token or user ID")
        
        if not account_activation_token.check_token(user, data['token']):
            raise serializers.ValidationError("Invalid or expired token")
        return data











# class UserCreateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = [
#             'email', 'first_name', 'last_name', 'phone_number',
#             'password', 'role'
#         ]
#         extra_kwargs = {
#             'password': {'write_only': True}
#         }
    
#     def create(self, validated_data):
#         password = validated_data.pop('password')
#         user = User(**validated_data)
#         user.set_password(password)
#         user.save()
#         return user

# class DetailedUserSerializer(UserSerializer):
#     learner_profile = LearnerProfileSerializer(read_only=True)
#     mentor_profile = MentorProfileSerializer(read_only=True)
#     facilitator_profile = FacilitatorProfileSerializer(read_only=True)
    
#     class Meta(UserSerializer.Meta):
#         fields = UserSerializer.Meta.fields + [
#             'learner_profile', 'mentor_profile', 'facilitator_profile'
#         ]