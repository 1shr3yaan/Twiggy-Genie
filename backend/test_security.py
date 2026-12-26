from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

password = "TwiggyTest123"

hashed = hash_password(password)

print("Correct password:", verify_password(password, hashed))
print("Wrong password:", verify_password("wrong", hashed))

token = create_access_token("test-user-001")

print("Decoded user:", decode_access_token(token))
print("Invalid token:", decode_access_token("invalid-token"))