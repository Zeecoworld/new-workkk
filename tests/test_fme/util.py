import uuid, pytest

def assert_valid_uuid(value):
    try:
        uuid.UUID(str(value))
    except ValueError:
        pytest.fail(f"UUID '{value}' is not valid.")
