from app.core.security import hash_password, verify_password, create_access_token, decode_access_token

print("--- PASSWORD HASHING ---")
plain = "mySecurePassword123"
hashed = hash_password(plain)
print(f"Hashed: {hashed}")
print(f"Verify correct password: {verify_password(plain, hashed)}")
print(f"Verify wrong password: {verify_password('wrongPassword', hashed)}")

print("\n--- JWT TOKENS ---")
token = create_access_token(subject="noel@example.com")
print(f"Token: {token[:50]}...")
decoded_subject = decode_access_token(token)
print(f"Decoded subject: {decoded_subject}")

print("\n--- INVALID TOKEN ---")
invalid_result = decode_access_token("this.is.not.a.valid.token")
print(f"Decoded invalid token: {invalid_result}")