from django.conf import settings
from tests.test_fme.feature.third_party_data import dojah_nin


def nin_callback(request, context):
    headers = request.headers
    assert headers.get('AppId') == settings.DOJAH_NIN_APP_ID
    assert headers.get('Authorization') == settings.DOJAH_NIN_SECRET_KEY
    context.status_code = 200
    return dojah_nin()
