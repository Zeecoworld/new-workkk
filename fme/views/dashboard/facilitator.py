from response import response
from fme.models.user import User
from django.conf import settings
from fme.helpers import swagger_data
from fme.models.invitation import Invitation
from drf_yasg.utils import swagger_auto_schema
from fme.models.facilitator import FacilitatorProfile
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.base import PaginationParamSerializer
from fme.views.base import OnlyAdminBaseView, ExceptLearnerBaseView
from fme.serializers.facilitator import CreateFacilitatorInvitationSerializer, FacilitatorProfileSerializer

class SendFacilitatorInvitationView(OnlyAdminBaseView):
    """
        This endpoint send invitation email to user (as facilitator)
    """
    @swagger_auto_schema(
        request_body=CreateFacilitatorInvitationSerializer,
        responses=swagger_data.doc_response('send_facilitator_invitation_data', 'Facilitator')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to send facilitator invitation'}
        serializer = CreateFacilitatorInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = FacilitatorProfile.create_profile(serializer.data)
        if profile:
            user = profile.user
            invitation_payload = {'email':user.email, 'role':User.Role.FACILITATOR, 'invited_by':request.user}
            invitation = Invitation.objects.create(**invitation_payload)
            if invitation.send_invitation_email():
                resp = {'status':200, 'message':'Facilitator invitation successfully sent'}
        return response(resp)

class ListFacilitatorView(ExceptLearnerBaseView, PaginationHandlerMixin):
    """
        This endpoint get paginated list of facilitator profile
    """
    @swagger_auto_schema(
        query_serializer=PaginationParamSerializer,
        responses=swagger_data.doc_response('empty', 'FacilitatorProfile')
    )
    def get(self, request):
        resp = {'status': 400, 'message': 'FacilitatorProfile not found'}
        parsed_params = PaginationParamSerializer(data=request.query_params)
        parsed_params.is_valid(raise_exception=True)
        parsed_params = parsed_params.data
        facilitator_qs = FacilitatorProfile.objects.select_related('user').all()
        self.page_size = parsed_params.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        paginate_qs = self.paginate_queryset(facilitator_qs, request, view=self)
        facilitator_serializer = FacilitatorProfileSerializer(paginate_qs, many=True).data
        if facilitator_serializer:
            resp = {'status': 200, 'data': self.get_paginated_response(facilitator_serializer)}
        return response(resp)
