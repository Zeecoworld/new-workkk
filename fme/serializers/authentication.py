import re
from fme.models.user import User
from rest_framework import serializers
from fme.serializers.base import BaseSerializer
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from fme.models.password_reset import PasswordResetToken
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


class ForgotPasswordSerializer(BaseSerializer):
    email = serializers.EmailField(help_text="Enter your registered email address")

    def validate_email(self, value):
        email = value.lower().strip()
        if not User.objects.filter(email=email).exists():
            raise serializers.ValidationError("No account found with this email address")
        return email

class VerifyPasswordResetCodeSerializer(BaseSerializer):
    """Step 2: Verify the code sent to email"""
    email = serializers.EmailField()
    verification_code = serializers.CharField(
        max_length=5,
        min_length=5,
        help_text="5-digit verification code sent to your email"
    )

    def validate_verification_code(self, value):
        if not value.isdigit() or len(value) != 5:
            raise serializers.ValidationError("Verification code must be exactly 5 digits")
        return value

    def validate(self, data):
        email = data.get('email')
        code = data.get('verification_code')
        
        token, error_msg = PasswordResetToken.verify_code(email, code)
        if error_msg:
            raise serializers.ValidationError(error_msg)
        
        data['token'] = token
        return data

class ResendPasswordResetCodeSerializer(BaseSerializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        email = value.lower().strip()
        if not User.objects.filter(email=email).exists():
            raise serializers.ValidationError("No account found with this email address")
        return email

class ResetPasswordSerializer(BaseSerializer):
    email = serializers.EmailField()
    verification_code = serializers.CharField(max_length=5, min_length=5)
    password = serializers.CharField(
        min_length=8,
        help_text="New password - minimum 8 characters"
    )
    confirm_password = serializers.CharField(
        min_length=8,
        help_text="Confirm your new password"
    )

    def validate_verification_code(self, value):
        if not value.isdigit() or len(value) != 5:
            raise serializers.ValidationError("Invalid verification code format")
        return value

    def validate_password(self, value):
        # Basic password validation
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long")
        
        if not re.search(r'[A-Za-z]', value):
            raise serializers.ValidationError("Password must contain at least one letter")
        
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Password must contain at least one number")
        
        return value

    def validate(self, data):
        # Check if passwords match
        if data.get('password') != data.get('confirm_password'):
            raise serializers.ValidationError("Passwords do not match")
        
        # Verify the token is still valid and verified
        email = data.get('email')
        code = data.get('verification_code')
        
        try:
            token = PasswordResetToken.objects.get(
                email=email,
                verification_code=code,
                status=PasswordResetToken.Status.VERIFIED
            )
            
            if token.is_expired():
                raise serializers.ValidationError("Verification code has expired")
                
            data['token'] = token
        except PasswordResetToken.DoesNotExist:
            raise serializers.ValidationError("Invalid or unverified code")