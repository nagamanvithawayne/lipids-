import os
import sys
import pytest
from datetime import datetime, timedelta

# Add the root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))


from app.auth import create_access_token, decode_access_token

# Mock environment variables
os.environ["SECRET_KEY"] = "testsecretkey"

def test_create_and_decode_access_token():
    # Mock data to encode
    data = {"sub": "testuser", "role": "admin"}
    
    # Create access token
    token = create_access_token(data)
    assert token is not None, "Token should not be None"
    
    # Decode the token
    decoded_payload = decode_access_token(token)
    assert decoded_payload is not None, "Decoded payload should not be None"
    
    # Validate the payload
    assert decoded_payload["sub"] == data["sub"], "Subject should match"
    assert decoded_payload["role"] == data["role"], "Role should match"
    assert "exp" in decoded_payload, "Expiration time should be present in the payload"
    
    # Validate expiration time
    exp_time = datetime.utcfromtimestamp(decoded_payload["exp"])
    assert exp_time > datetime.utcnow(), "Token should not be expired"

def test_decode_access_token_invalid_token():
    # Test decoding an invalid token
    invalid_token = "invalid.token.value"
    decoded_payload = decode_access_token(invalid_token)
    assert decoded_payload is None, "Decoded payload should be None for an invalid token"