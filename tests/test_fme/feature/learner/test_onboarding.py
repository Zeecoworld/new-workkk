import pytest
from model_bakery import baker
from django.urls import reverse
from django.conf import settings
from rest_framework import status
from tests.test_fme.feature import response_data
from tests.test_fme.util import assert_valid_uuid
from fme.models.nin import NinVerificationProcess
from tests.test_fme.feature.third_party_data import dojah_nin

pytestmark = pytest.mark.django_db

class TestVerifyNinEndpoint:
    dojah_nin_url = settings.DOJAH_NIN_VALIDATION_URL
    termii_sms_url = f'{settings.TERMII_SMS_BASE_URL}/api/sms/send'

    def test_nin_verification_start(self, api_client, requests_mock):
        nin = '11884304806'
        requests_mock.get(f'{self.dojah_nin_url}?nin={nin}', json=response_data.nin_callback)
        requests_mock.post(self.termii_sms_url, json={})
        response = api_client().post(reverse('verify_nin'), data={'nin':nin}, format='json')
        resp_data = response.data
        nin_v_process = NinVerificationProcess.objects.first()
        expected_json = {
            'verification_id':'', # valid uuid here
            'message':'NIN verification process successfully started and OTP sent'
        }
        assert response.status_code == status.HTTP_200_OK
        assert nin_v_process.user is None
        assert nin_v_process.nin.isdigit()
        assert len(nin_v_process.nin) == 11
        assert len(nin_v_process.verification_token) == 5
        assert 'data' in resp_data
        assert expected_json.keys() == resp_data['data'].keys()
        assert resp_data['data']['message'] == expected_json['message']
        assert_valid_uuid(resp_data['data']['verification_id'])
        nin_detail_keys = nin_v_process.nin_detail.keys()
        assert 'first_name' in nin_detail_keys
        assert 'photo' not in nin_detail_keys

    def test_nin_verification_required_nin(self, api_client):
        expected_json = {'nin':['This field is required.']}
        response = api_client().post(reverse('verify_nin'), data={}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == expected_json

    @pytest.mark.parametrize("parsed_nin, expected_err_msg", [
        ('', 'This field may not be blank.'),
        (None, 'This field may not be null.'), ('1188430480', 'Invalid nin supplied'), 
        ('iuej983h873', 'Invalid nin supplied'), ('wrongnin937', 'Invalid nin supplied'), 
    ])
    def test_nin_verification_with_invalid_nin(self, api_client, parsed_nin, expected_err_msg):
        response = api_client().post(reverse('verify_nin'), data={'nin':parsed_nin}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'nin':[expected_err_msg]}


class TestFinalizeNinVerificationEndpoint:

    def test_finalize_nin_verification(self, api_client):
        token = '09472'
        nin_detail = dojah_nin()['entity']
        nin_detail.pop('photo')
        nin_v_process = baker.make(
            NinVerificationProcess,  _fill_optional=True, verification_token=token, nin_detail=nin_detail
        )
        expected_json = {
            'message':'Nin verification successfully completed',
            'nin_detail': nin_detail, 'verification_id':nin_v_process.id
        }
        payload = {'token':token, 'verification_id':nin_v_process.id}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_200_OK
        resp_data = response.data
        assert 'data' in resp_data
        assert resp_data['data'].keys() == expected_json.keys()
        assert resp_data['data']['message'] == expected_json['message']

    def test_finalize_nin_verification_required_token(self, api_client):
        expected_json = {'token':['This field is required.']}
        payload = {'verification_id':'5da6becb-f441-4421-b78e-2dc9276bb454'}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == expected_json

    def test_finalize_nin_verification_required_verification_id(self, api_client):
        expected_json = {'verification_id':['This field is required.']}
        response = api_client().post(reverse('finalize_nin_verification'), data={'token':'12345'}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == expected_json

    def test_finalize_nin_verification_with_incorrect_token(self, api_client):
        correct_token = '09472'
        nin_detail = dojah_nin()['entity']
        nin_detail.pop('photo')
        nin_v_process = baker.make(
            NinVerificationProcess,  _fill_optional=True, verification_token=correct_token, nin_detail=nin_detail
        )
        expected_json = {'detail':'Incorrect nin verification token'}
        payload = {'token':'12345', 'verification_id':nin_v_process.id}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == expected_json

    def test_finalize_nin_verification_with_not_found_verification_id(self, api_client):
        unavailable_verification_id = '5da6becb-f441-4421-b78e-2dc9276bb454'
        expected_json = {'detail':'Nin verification process not found'}
        payload = {'token':'12345', 'verification_id':unavailable_verification_id}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.data == expected_json

    @pytest.mark.parametrize("parsed_token, expected_err_msg", [
        ('ujeyt', 'Invalid token supplied'), ('', 'This field may not be blank.'), 
        ('1234', 'Invalid token supplied'), (None, 'This field may not be null.')
    ])
    def test_finalize_nin_verification_with_invalid_token(self, api_client, parsed_token, expected_err_msg):
        payload = {'token':parsed_token, 'verification_id':'5da6becb-f441-4421-b78e-2dc9276bb454'}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'token':[expected_err_msg]}

    @pytest.mark.parametrize("parsed_verification_id, expected_err_msg", [
        (None, 'This field may not be null.'),
        ('anythinghere', 'Must be a valid UUID.'), ('', 'Must be a valid UUID.'), 
        ('5da6becb-f441-4421-b78e', 'Must be a valid UUID.'), ('1234567890', 'Must be a valid UUID.')
    ])
    def test_finalize_nin_verification_with_invalid_uuid_as_verification_id(self, api_client, parsed_verification_id, expected_err_msg):
        payload = {'token':'12345', 'verification_id':parsed_verification_id}
        response = api_client().post(reverse('finalize_nin_verification'), data=payload, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {'verification_id':[expected_err_msg]}

# class TestNinVerificationTokenResendEndpoint:
#     termii_sms_url = f'{settings.TERMII_SMS_BASE_URL}/api/sms/send'

#     def test_nin_verification_token_resend(self, api_client, requests_mock):
#         requests_mock.post(self.termii_sms_url, json={})
#         nin_detail = dojah_nin()['entity']
#         nin_detail.pop('photo')
#         nin_v_process = baker.make(
#             NinVerificationProcess,  _fill_optional=True, verification_token='12345', nin_detail=nin_detail
#         )
#         payload = {'verification_id':nin_v_process.id}
#         expected_json = {
#             'verification_id':nin_v_process.id, 'message':'NIN verification token successfully resent'
#         }
#         response = api_client().post(reverse('nin_verification_token_resend'), data=payload, format='json')
#         assert response.status_code == status.HTTP_200_OK
#         assert response.data == expected_json

#     def test_nin_verification_token_resend_with_invalid_uuid_as_verification_id(self, api_client):
#         invalid_verification_id_list = ['anythinghere', '', '5da6becb-f441-4421-b78e', '1234567890']
#         expected_json = {'verification_id':['Must be a valid UUID.']}
#         payload = {'verification_id':random.choice(invalid_verification_id_list)}
#         response = api_client().post(reverse('nin_verification_token_resend'), data=payload, format='json')
#         assert response.status_code == status.HTTP_400_BAD_REQUEST
#         assert response.data == expected_json
