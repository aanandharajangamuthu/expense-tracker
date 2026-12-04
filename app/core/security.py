
from pwdlib import PasswordHash

# Create a password hashing instance using recommended algorithms
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Convert plain-text password into a secure hash."""
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Verify plain-text password against stored hash."""
    return password_hash.verify(
        plain_password,
        hashed_password
    )
