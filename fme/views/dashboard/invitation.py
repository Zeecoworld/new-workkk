from response import response
from fme.models.user import User
from django.conf import settings
from fme.views.base import BaseView
from fme.helpers import swagger_data
from fme.models.invitation import Invitation
from fme.views.base import OnlyAdminBaseView
from drf_yasg.utils import swagger_auto_schema
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.base import PaginationParamSerializer
from fme.serializers.invitation import InvitationSerializer
from fme.serializers.invitation import AcceptInviteAndSetPasswordSerializer, RejectInviteSerializer

class AcceptInviteAndSetPasswordView(BaseView):
    """
        This endpoint accept users invitation and set password
    """
    @swagger_auto_schema(
        request_body=AcceptInviteAndSetPasswordSerializer,
        responses=swagger_data.doc_response('accept_invite_and_set_password_data', 'User')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to accept invitation'}
        serializer = AcceptInviteAndSetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.data
        invitation = Invitation.objects.filter(id=payload['token']).first()
        if invitation:
            err_message = invitation.try_accept()
            if not err_message:
                user = User.objects.filter(email=invitation.email).first()
                if user: 
                    user.set_new_password(payload['password'])
                    resp = {'status':200, 'message':'Invitation accepted! and new password successfully set'}
                else: resp['message'] = 'User not found'
            else: resp['message'] = err_message
        else:
            resp = {'status':400, 'message':'Invalid or unknown invitation.'}
        return response(resp)


class RejectInviteView(BaseView):
    """
        This endpoint reject user invitation
    """
    @swagger_auto_schema(
        request_body=RejectInviteSerializer,
        responses=swagger_data.doc_response('reject_invite_data', 'User')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to reject invitation'}
        serializer = RejectInviteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = Invitation.objects.filter(id=serializer.data['token']).first()
        if invitation and invitation.status != Invitation.Status.REJECTED:
            resp['message'] = invitation.try_reject()
            if not resp['message']:
                resp = {'status':200, 'message':'Invitation successfully declined'}
        return response(resp)


class ListInvitationView(OnlyAdminBaseView, PaginationHandlerMixin):
    """
        This endpoint get paginated list of invitation
    """
    @swagger_auto_schema(
        query_serializer=PaginationParamSerializer,
        responses=swagger_data.doc_response('list_invitation_data', 'Invitation')
    )
    def get(self, request):
        resp = {'status': 400, 'message': 'Invitation not found'}
        parsed_params = PaginationParamSerializer(data=request.query_params)
        parsed_params.is_valid(raise_exception=True)
        parsed_params = parsed_params.data
        invitation_qs = Invitation.objects.select_related('invited_by').all()
        self.page_size = parsed_params.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        paginate_qs = self.paginate_queryset(invitation_qs, request, view=self)
        invitation_serializer = InvitationSerializer(paginate_qs, many=True).data
        if invitation_serializer:
            resp = {'status': 200, 'data': self.get_paginated_response(invitation_serializer)}
        return response(resp)
