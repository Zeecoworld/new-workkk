from response import response
from django.conf import settings
from fme.helpers import swagger_data
from fme.models.skill_area import SkillArea
from fme.views.base import OnlyAdminBaseView
from drf_yasg.utils import swagger_auto_schema
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.base import PaginationParamSerializer
from fme.serializers.skill_area import SkillAreaSerializer

class CreateSkillAreaView(OnlyAdminBaseView):
    """
        This endpoint to create skill-area
    """
    @swagger_auto_schema(
        request_body=SkillAreaSerializer,
        responses=swagger_data.doc_response('empty', 'User')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable create skill area'}
        serializer = SkillAreaSerializer(data=request.data, context={'user':request.user})
        serializer.is_valid(raise_exception=True)
        skill_area = serializer.save()
        if skill_area:
            resp = {'status':201, 'data':skill_area}
        return response(resp)

class ListSkillAreaView(OnlyAdminBaseView, PaginationHandlerMixin):
    """
        This endpoint get paginated list of skill area
    """
    @swagger_auto_schema(
        query_serializer=PaginationParamSerializer,
        responses=swagger_data.doc_response('empty', 'Invitation')
    )
    def get(self, request):
        resp = {'status': 400, 'message': 'Skill Area not found'}
        parsed_params = PaginationParamSerializer(data=request.query_params)
        parsed_params.is_valid(raise_exception=True)
        parsed_params = parsed_params.data
        invitation_qs = SkillArea.objects.all()
        self.page_size = parsed_params.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        paginate_qs = self.paginate_queryset(invitation_qs, request, view=self)
        invitation_serializer = SkillAreaSerializer(paginate_qs, many=True).data
        if invitation_serializer:
            resp = {'status': 200, 'data': self.get_paginated_response(invitation_serializer)}
        return response(resp)
