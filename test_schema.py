
from app.schemas.user import UserCreate

# Valid user data
user = UserCreate(
    name="Alice",
    email="alice@example.com",
    password="SecurePass123"
)

print(user)
print("Name:", user.name)
print("Email:", user.email)


# Invalid user data
try:
    invalid_user = UserCreate(
        name="A",
        email="invalid-email",
        password="123"
    )
except Exception as e:
    print("\nValidation failed:")
    print(e)
