import pytz
from django.conf import settings
from datetime import date, timedelta
from rest_framework import serializers
from fme.models.session import Session
from helpers.date import get_valid_date
from fme.serializers.base import BaseSerializer

class CreateSessionSerializer(BaseSerializer):
    title = serializers.CharField(max_length=100)
    start_time = serializers.TimeField()
    end_time = serializers.TimeField()
    date = serializers.DateField()
    all_day = serializers.BooleanField(default=False)
    session_type = serializers.ChoiceField(choices=Session.SESSION_TYPES_CHOICES)
    location_type = serializers.ChoiceField(choices=Session.LOCATION_TYPES_CHOICES)
    meeting_link = serializers.URLField(allow_blank=True)
    participants = serializers.CharField(allow_blank=True)
    description = serializers.CharField(allow_blank=True)
    reminder = serializers.ChoiceField(choices=Session.REMINDERS_CHOICES, default='30 minutes before')

class SessionRequestSerializer(BaseSerializer):
    page = serializers.IntegerField(min_value=1, required=False)
    page_size = serializers.IntegerField(min_value=1, required=False)
    session_type = serializers.ChoiceField(choices=Session.SESSION_TYPES_CHOICES, required=False)
    end_date = serializers.DateField(input_formats=['%Y-%m-%d',], allow_null=False, required=False)
    start_date = serializers.DateField(input_formats=['%Y-%m-%d',], allow_null=False, required=False)

    def to_representation(self, obj):
        data = super().to_representation(obj)
        data.pop('page', None)
        # prepare dates for correctness
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        if end_date:
            # if only end_date is set, use it as start_date
            if not start_date:
                data['start_date'] = data.pop('end_date')
            else:
                # since dates format is ISO 8601(Y-m-d), hence use lexicographical sorting
                if start_date > end_date:
                    # set date in right order, if incorrectly set
                    data.update({'start_date':end_date, 'end_date':start_date})
        return data

    @property
    def filter_params(self):
        filters = {}
        data = self.data
        session_type = data.get('session_type')
        if session_type:
            filters['session_type'] = session_type
        end_date = data.pop('end_date', None)
        start_date = data.pop('start_date', None)
        if start_date:
            tz = pytz.timezone(settings.TIME_ZONE)
            start_date = get_valid_date(start_date)[0]
            tz_aware_start_date = start_date.replace(tzinfo=tz)
            end_date = get_valid_date(end_date)[0] if end_date else date.today()
            # make the date inclusive for filter
            end_date += timedelta(days=1)
            tz_aware_end_date = end_date.replace(tzinfo=tz)
            filters.update({'date__range':[tz_aware_start_date, tz_aware_end_date]})
        return filters

class SessionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        exclude = ('updated_at', 'created_by')
