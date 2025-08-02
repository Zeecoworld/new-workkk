import secrets
from django.db import models
from fme.models.user import User
from fme.models.base import BaseModel
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

class PasswordResetToken(BaseModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        VERIFIED = 'VERIFIED', 'Verified'
        EXPIRED = 'EXPIRED', 'Expired'
        USED = 'USED', 'Used'
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    email = models.EmailField()
    verification_code = models.CharField(max_length=5, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email', 'verification_code']),
            models.Index(fields=['status']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.verification_code:
            self.verification_code = self.generate_verification_code()
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=getattr(settings, 'PASSWORD_RESET_CODE_TIMEOUT', 15))
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_verification_code():
        """Generate a 5-digit verification code"""
        return f"{secrets.randbelow(90000) + 10000:05d}"
    
    def is_expired(self):
        """Check if the token has expired"""
        return timezone.now() > self.expires_at
    
    def mark_as_expired(self):
        """Mark token as expired"""
        self.status = self.Status.EXPIRED
        self.save(update_fields=['status'])
    
    def mark_as_verified(self):
        """Mark token as verified"""
        self.status = self.Status.VERIFIED
        self.verified_at = timezone.now()
        self.save(update_fields=['status', 'verified_at'])
    
    def mark_as_used(self):
        """Mark token as used after password reset"""
        self.status = self.Status.USED
        self.save(update_fields=['status'])
    
    @classmethod
    def create_for_user(cls, user):
        """Create a new password reset token for user and expire old ones"""
        # Expire any existing pending tokens for this user
        cls.objects.filter(
            user=user, 
            status=cls.Status.PENDING
        ).update(status=cls.Status.EXPIRED)
        
        # Create new token
        return cls.objects.create(
            user=user,
            email=user.email
        )
    
    @classmethod
    def verify_code(cls, email, code):
        """Verify the code and return the token if valid"""
        try:
            token = cls.objects.get(
                email=email,
                verification_code=code,
                status=cls.Status.PENDING
            )
            
            if token.is_expired():
                token.mark_as_expired()
                return None, "Verification code has expired"
            
            token.mark_as_verified()
            return token, None
            
        except cls.DoesNotExist:
            return None, "Invalid verification code"
    
    def __str__(self):
        return f"Password reset token for {self.email} - {self.verification_code}"