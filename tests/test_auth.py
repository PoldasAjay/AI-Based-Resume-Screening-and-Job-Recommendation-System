from utils.auth import hash_password, verify_password

def test_password_hash_roundtrip():
    encoded = hash_password("TestPassword123")
    assert verify_password("TestPassword123", encoded)
    assert not verify_password("wrong", encoded)
