from response import response
from django.conf import settings
from fme.models.user import User
from fme.helpers import swagger_data
from django.core.mail import send_mail
from drf_yasg.utils import swagger_auto_schema
from fme.views.base import BaseView
from fme.models.password_reset import PasswordResetToken
from fme.serializers.authentication import (
    ForgotPasswordSerializer,
    VerifyPasswordResetCodeSerializer,
    ResendPasswordResetCodeSerializer,
    ResetPasswordSerializer
)


class ForgotPasswordView(BaseView):
    """
    Step 1: Request password reset - send verification code to email
    """
    @swagger_auto_schema(
        request_body=ForgotPasswordSerializer,
        responses=swagger_data.doc_response('empty', 'ForgotPassword')
    )
    def post(self, request):
        resp = {'status': 400, 'message': 'Unable to send password reset code'}
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)
        
        # Create password reset token
        token = PasswordResetToken.create_for_user(user)
        
        # Send email with verification code
        subject = 'Password Reset Verification Code - SkillUp Nigeria'
        message = f"""
        Hello {user.get_full_name()},

        You have requested to reset your password for SkillUp Nigeria.

        Your verification code is: {token.verification_code}

        This code will expire in 15 minutes.

        If you did not request this password reset, please ignore this email.

        Regards,
        SkillUp Nigeria Team
                """
        
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.FME_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False
            )
            resp = {
                'status': 200,
                'message': 'Verification code sent to your email address',
                'data': {
                    'email': email,
                    'message': 'Enter verification code sent to your email'
                }
            }
        except Exception as e:
            print(f'Error sending password reset email: {e}')
            resp = {'status': 500, 'message': 'Failed to send verification code'}
        
        return response(resp)


class VerifyPasswordResetCodeView(BaseView):
    """
    Step 2: Verify the code sent to email
    """
    @swagger_auto_schema(
        request_body=VerifyPasswordResetCodeSerializer,
        responses=swagger_data.doc_response('empty', 'VerifyCode')
    )
    def post(self, request):
        resp = {'status': 400, 'message': 'Invalid verification code'}
        serializer = VerifyPasswordResetCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Token verification is done in serializer validation
        token = serializer.validated_data['token']
        
        resp = {
            'status': 200,
            'message': 'Code verified successfully',
            'data': {
                'email': token.email,
                'verification_code': token.verification_code,
                'message': 'Please enter your new password'
            }
        }
        
        return response(resp)


class ResendPasswordResetCodeView(BaseView):
    """
    Resend verification code
    """
    @swagger_auto_schema(
        request_body=ResendPasswordResetCodeSerializer,
        responses=swagger_data.doc_response('empty', 'ResendCode')
    )
    def post(self, request):
        resp = {'status': 400, 'message': 'Unable to resend verification code'}
        serializer = ResendPasswordResetCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)
        
        # Create new password reset token
        token = PasswordResetToken.create_for_user(user)
        
        # Send email with new verification code
        subject = 'Password Reset Verification Code - SkillUp Nigeria'
        message = f"""
        Hello {user.get_full_name()},

        Your new verification code is: {token.verification_code}

        This code will expire in 15 minutes.

        Regards,
        SkillUp Nigeria Team
                """
        
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.FME_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False
            )
            resp = {
                'status': 200,
                'message': 'New verification code sent to your email',
                'data': {
                    'email': email
                }
            }
        except Exception as e:
            print(f'Error resending password reset email: {e}')
            resp = {'status': 500, 'message': 'Failed to resend verification code'}
        
        return response(resp)


class ResetPasswordView(BaseView):
    """
    Step 3: Reset password after code verification
    """
    @swagger_auto_schema(
        request_body=ResetPasswordSerializer,
        responses=swagger_data.doc_response('empty', 'ResetPassword')
    )
    def post(self, request):
        resp = {'status': 400, 'message': 'Unable to reset password'}
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        token = serializer.validated_data['token']
        new_password = serializer.validated_data['password']
        
        try:
            # Get the user and update password
            user = token.user
            user.set_password(new_password)
            
            # Ensure user is active if they were disabled
            if user.status == User.Status.DISABLED:
                user.status = User.Status.ACTIVE
                user.is_active = True
            
            user.save()
            
            # Mark token as used
            token.mark_as_used()
            
            # Expire all other password reset tokens for this user
            PasswordResetToken.objects.filter(
                user=user,
                status__in=[PasswordResetToken.Status.PENDING, PasswordResetToken.Status.VERIFIED]
            ).exclude(id=token.id).update(status=PasswordResetToken.Status.EXPIRED)
            
            resp = {
                'status': 200,
                'message': 'Password reset successfully. You can now login with your new password.',
                'data': {
                    'message': 'Password has been reset successfully'
                }
            }
            
        except Exception as e:
            print(f'Error resetting password: {e}')
            resp = {'status': 500, 'message': 'An error occurred while resetting password'}
        
        return response(resp)