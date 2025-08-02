from response import response
from django.conf import settings
from fme.helpers import swagger_data
from drf_yasg.utils import swagger_auto_schema
from fme.models.assessment import PreAssessmentBatch
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.base import PaginationParamSerializer
from fme.views.base import OnlyAdminBaseView, ExceptLearnerBaseView
from fme.serializers.assessment import (
    CreatePreAssessmentBatchSerializer, PreAssessmentBatchSerializer, PreAssesmentParamSerializer
)

class CreatePreAssessmentView(OnlyAdminBaseView):
    """
        This endpoint create pre assessment
    """
    @swagger_auto_schema(
        request_body=CreatePreAssessmentBatchSerializer,
        responses=swagger_data.doc_response('empty', 'PreAssessment')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to create pre assessment'}
        serializer = CreatePreAssessmentBatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assessment = PreAssessmentBatch.objects.create(**serializer.data, created_by=request.user)
        if assessment:resp = {'status':201, 'data':assessment}
        return response(resp)

class ListPreAssessmentView(ExceptLearnerBaseView, PaginationHandlerMixin):
    """
        This endpoint fetch paginated list of pre assessment
    """
    @swagger_auto_schema(
        query_serializer=PaginationParamSerializer,
        responses=swagger_data.doc_response('empty', 'PreAssessment')
    )
    def get(self, request):
        resp = {'status': 400, 'message': 'PreAssessmentBatch not found'}
        parsed_params = PaginationParamSerializer(data=request.query_params)
        parsed_params.is_valid(raise_exception=True)
        parsed_params = parsed_params.data
        pre_assessment_qs = PreAssessmentBatch.objects.select_related('user').all()
        self.page_size = parsed_params.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        paginate_qs = self.paginate_queryset(pre_assessment_qs, request, view=self)
        pre_assessment_serializer = PreAssessmentBatchSerializer(paginate_qs, many=True).data
        if pre_assessment_serializer:
            resp = {'status': 200, 'data': self.get_paginated_response(pre_assessment_serializer)}
        return response(resp)

class UpdatePreAssessmentStatusToActiveView(OnlyAdminBaseView):
    """
        This endpoint change all pre assessement status to inactive and only selected one to active by admin and school-admin
    """
    @swagger_auto_schema(
        query_serializer=PreAssesmentParamSerializer,
        responses=swagger_data.doc_response('empty', 'PreAssessment')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to update pre assessment status'}
        serializer = PreAssesmentParamSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        _, err_msg = PreAssessmentBatch.set_active_pre_assessment(serializer.data['pre_assessment_id'])
        if not err_msg:
            resp = {'status':200, 'message':'Successfully update pre assessment status to active'}
        else: resp['message'] = err_msg
        return response(resp)
