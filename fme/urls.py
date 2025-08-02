from django.urls import path, include
from fme.views.learner import onboarding
from fme.views.dashboard import administrator, learner, facilitator, invitation, authentication

dashboard_url = [
    # authentication
    path('login', authentication.LoginView.as_view(), name='login'),
    path('logout', authentication.LogoutView.as_view(), name='logout'),

    # invitation
    path('invite_facilitator', facilitator.SendFacilitatorInvitationView.as_view(), name='invite_facilitator'),
    path('accept_invite_and_set_password', invitation.AcceptInviteAndSetPasswordView.as_view(), name='accept_invite_and_set_password'),
    path('reject_invite', invitation.RejectInviteView.as_view(), name='reject_invite'),
    path('list_invitation', invitation.ListInvitationView.as_view(), name='list_invitation'),
 
    # only admin
    path('change_user_status', administrator.ChangeUserStatusView.as_view(), name='change_user_status'),
    path('list_learner', learner.ListLearnerView.as_view(), name='list_learner'),
]

documented_urls = [
    # nin verification and onbaording
    path('verify_nin', onboarding.VerifyNinView.as_view(), name='verify_nin'),
    path('create_learner_profile', onboarding.CreateLearnerView.as_view(), name='create_learner_profile'),
    path('finalize_nin_verification', onboarding.FinalizeNinVerificationView.as_view(), name='finalize_nin_verification'),
    path('nin_verification_token_resend', onboarding.NinVerificationTokenResendView.as_view(), name='nin_verification_token_resend'),

    # dashboard
    path('dashboard/', include(dashboard_url)),
]
