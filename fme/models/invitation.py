from django.db import models
from django.conf import settings
from fme.models.user import User
from django.utils import timezone
from fme.models.base import BaseModel
from django.core.mail import send_mail


class Invitation(BaseModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        EXPIRED = 'EXPIRED', 'Expired'
        REJECTED = 'REJECTED', 'Rejected'
    
    email = models.EmailField()
    expires_at = models.DateTimeField()
    role = models.CharField(max_length=20, choices=User.Role.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    invited_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_invitations')
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(days=settings.INVITATION_TTL)  # 7-day expiry
        super().save(*args, **kwargs)
    
    def send_invitation_email(self):
        send_mail_resp = None
        try:
            subject = 'Invitation to Join Digital Training Academy Platform'
            invite_url = f"{settings.FME_ACCEPT_INVITE_URL}?token={self.id}"
            message = f"""
            Hello,
            
            You have been invited to join Digital Training Academy as a {self.role}.
            Please click the link below to accept the invitation:
            {invite_url}
            
            This invitation expires on {self.expires_at}.
            
            Regards,
            The Team Admin
            """
            send_mail_resp = send_mail(subject, message, settings.FME_FROM_EMAIL, [self.email], fail_silently=False)
        except Exception as e:
            print('An error occur while trying to send invitation email: reason', e)
        return send_mail_resp

    def try_accept(self):
        return self.accept_or_reject(Invitation.Status.ACCEPTED)
    
    def try_reject(self):
        return self.accept_or_reject(Invitation.Status.REJECTED)

    def accept_or_reject(self, status):
        message = None
        # Check if the invitation is still pending
        if self.status != Invitation.Status.PENDING:
            if self.status == Invitation.Status.ACCEPTED:
                message = 'This invitation has already been accepted.'
            elif self.status == Invitation.Status.EXPIRED:
                message = 'This invitation has expired.'
        # Check if the invitation has expired
        if self.expires_at < timezone.now():
            self.status = Invitation.Status.EXPIRED
            message = 'This invitation has expired.'
        else:
            # If valid, proceed with the invitation acceptance or reject
            self.status =  status
        self.save()
        return message
