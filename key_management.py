from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from pathlib import Path


# Directory where all keys will be stored
KEYS_DIR = Path("keys")


def generate_rsa_key_pair(entity_name):
    """
    Generate an RSA private/public key pair
    for a given entity (university or student).
    """

    # Ensure the keys directory exists
    KEYS_DIR.mkdir(exist_ok=True)

    private_key_path = KEYS_DIR / f"{entity_name}_private.pem"
    public_key_path = KEYS_DIR / f"{entity_name}_public.pem"

    # Avoid accidentally replacing existing keys
    if private_key_path.exists() or public_key_path.exists():
        print(f"Keys for {entity_name} already exist. Skipping generation.")
        return

    # Generate RSA private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    # Extract the corresponding public key
    public_key = private_key.public_key()

    # Save private key
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    with open(private_key_path, "wb") as file:
        file.write(private_pem)

    # Save public key
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(public_key_path, "wb") as file:
        file.write(public_pem)

    print(f"{entity_name.capitalize()} RSA keys generated successfully.")


def generate_all_keys():
    """Generate key pairs for both university and student."""

    generate_rsa_key_pair("university")
    generate_rsa_key_pair("student")


def load_private_key(entity_name):
    """Load an entity's RSA private key from its PEM file."""

    private_key_path = KEYS_DIR / f"{entity_name}_private.pem"

    with open(private_key_path, "rb") as file:
        private_key = serialization.load_pem_private_key(
            file.read(),
            password=None
        )

    return private_key


def load_public_key(entity_name):
    """Load an entity's RSA public key from its PEM file."""

    public_key_path = KEYS_DIR / f"{entity_name}_public.pem"

    with open(public_key_path, "rb") as file:
        public_key = serialization.load_pem_public_key(file.read())

    return public_key


if __name__ == "__main__":
    generate_all_keys()
