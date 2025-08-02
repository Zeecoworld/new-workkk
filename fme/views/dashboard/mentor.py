from response import response
from fme.models.user import User
from django.conf import settings
from fme.helpers import swagger_data
from fme.models.mentor import MentorProfile
from fme.models.invitation import Invitation
from drf_yasg.utils import swagger_auto_schema
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.base import PaginationParamSerializer
from fme.views.base import OnlyAdminBaseView, ExceptLearnerBaseView
from fme.serializers.mentor import CreateMentorInvitationSerializer, MentorProfileSerializer

class SendMentorInvitationView(OnlyAdminBaseView):
    """
        This endpoint send invitation email to user (as Mentor)
    """
    @swagger_auto_schema(
        request_body=CreateMentorInvitationSerializer,
        responses=swagger_data.doc_response('empty', 'Mentor')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to send mentor invitation'}
        serializer = CreateMentorInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = MentorProfile.create_profile(serializer.data)
        if profile:
            user = profile.user
            invitation_payload = {'email':user.email, 'role':User.Role.MENTOR, 'invited_by':request.user}
            invitation = Invitation.objects.create(**invitation_payload)
            if invitation.send_invitation_email():
                resp = {'status':200, 'message':'Mentor invitation successfully sent'}
        return response(resp)

class ListMentorView(ExceptLearnerBaseView, PaginationHandlerMixin):
    """
        This endpoint get paginated list of mentor profile
    """
    @swagger_auto_schema(
        query_serializer=PaginationParamSerializer,
        responses=swagger_data.doc_response('empty', 'MentorProfile')
    )
    def get(self, request):
        resp = {'status': 400, 'message': 'MentorProfile not found'}
        parsed_params = PaginationParamSerializer(data=request.query_params)
        parsed_params.is_valid(raise_exception=True)
        parsed_params = parsed_params.data
        mentor_qs = MentorProfile.objects.select_related('user').all()
        self.page_size = parsed_params.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        paginate_qs = self.paginate_queryset(mentor_qs, request, view=self)
        mentor_serializer = MentorProfileSerializer(paginate_qs, many=True).data
        if mentor_serializer:
            resp = {'status': 200, 'data': self.get_paginated_response(mentor_serializer)}
        return response(resp)
