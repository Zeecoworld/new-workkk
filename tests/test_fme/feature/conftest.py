""" collection of common pytest fixture """
import pytest
from fme.models.user import User
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

def pytest_collection_modifyitems(items):
    """ pytest_collection_modifyitems """
    for item in items:
        item.add_marker('feature')

@pytest.fixture
def api_client():
    """ api_client """
    return APIClient

@pytest.fixture
def auth_token():
    """ auth_token """
    payload = {
        'is_superuser': True,
        'role': User.Role.ADMIN,
        'status': User.Status.ACTIVE,
        'first_name': 'Admin', 'last_name': 'Admin', 'email':'admin@gmail.com'
    }
    user = User.objects.create_superuser(
        username=payload['email'].split('@')[0],
        password='pa55w0rd', **payload
    )
    token = Token.objects.create(user=user)
    return f'Token {token.key}'

@pytest.fixture(autouse=True)
def run_around_tests():
    """ setup and teardown"""
    # before test
    yield  #test
    # after test
