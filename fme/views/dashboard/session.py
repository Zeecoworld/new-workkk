from response import response
from django.conf import settings
from django.utils import timezone
from fme.helpers import swagger_data
from django.db.models import Count, Q
from fme.models.session import Session
from fme.models.session import Session
from drf_yasg.utils import swagger_auto_schema
from fme.views.base import ExceptLearnerBaseView
from fme.helpers.pagination import PaginationHandlerMixin
from fme.serializers.session import SessionListSerializer, SessionRequestSerializer, CreateSessionSerializer


class SessionView(ExceptLearnerBaseView, PaginationHandlerMixin):
    """
        This endpoint fetch and filter meeting/event sessions
    """
    @swagger_auto_schema(
        query_serializer=SessionRequestSerializer,
        responses=swagger_data.doc_response('empty', 'Session')
    )
    def get(self, request):
        serializer = SessionRequestSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        self.page_size = serializer.data.get('page_size', settings.DEFAULT_PAGINATION_SIZE)
        sessions_qs = Session.objects.filter(**serializer.filter_params)
        paginate_qs = self.paginate_queryset(sessions_qs, request, view=self)
        serializer = SessionListSerializer(paginate_qs, many=True)
        return response(
            {'status': 200, 'data': self.get_paginated_response(serializer.data)}
        )


    """
        This endpoint create meeting/event session
    """
    @swagger_auto_schema(
        request_body=CreateSessionSerializer,
        responses=swagger_data.doc_response('empty', 'Session')
    )
    def post(self, request):
        resp = {'status':400, 'message':'Unable to create session'}
        serializer = CreateSessionSerializer(data=request.data)
        if serializer.is_valid():
            session = Session.objects.create(**serializer.data, created_by=request.user)
            if session:resp = {'status':201, 'data':session}
        return response(resp)


class SessionMeetingAndEventToday(ExceptLearnerBaseView):
    """
        This endpoint fetch total count of meeting and event sessions today
    """
    @swagger_auto_schema(
        responses=swagger_data.doc_response('empty', 'Session')
    )
    def get(self, request):
        resp = {'status':400, 'message':'Unable to fetch session count'}
        today = timezone.now().date()
        result = Session.objects.filter(date=today).aggregate(
            total_meetings=Count('id', filter=Q(session_type='Meeting')),
            total_events=Count('id', filter=Q(session_type='Event'))
        )
        if result:resp = {'status':200, 'data':result}
        return response(resp)
