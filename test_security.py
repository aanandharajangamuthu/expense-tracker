
from app.core.security import hash_password, verify_password

# Original password
password = "SecurePass123"

# Generate password hash
hashed_password = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed_password)

# Verify correct password
print(
    "Correct password:",
    verify_password(password, hashed_password)
)

# Verify incorrect password
print(
    "Incorrect password:",
    verify_password("WrongPassword123", hashed_password)
)
