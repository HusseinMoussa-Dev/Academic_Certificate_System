import os
import base64

from cryptography.exceptions import InvalidTag, InvalidSignature

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from cryptography_operations import (
    sign_certificate,
    verify_certificate_signature,
    encrypt_certificate,
    decrypt_certificate,
    encrypt_aes_key,
    decrypt_aes_key
)

from key_management import load_private_key

from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes


certificate = {
    "certificate_id": "SECURITY-TEST-001",
    "student_name": "Hussein Moussa",
    "student_id": "42130941",
    "degree": "MSc Computer and Communication Engineering",
    "gpa": "3.8/4.00",
    "graduation_year": 2027,
    "university": "Lebanese International University",
    "issue_date": "2026-12-24"
}


# Generate signature
signature = sign_certificate(certificate)

# Encrypt certificate
encrypted_package, aes_key = encrypt_certificate(
    certificate,
    signature
)

# Encrypt AES key
encrypted_aes_key = encrypt_aes_key(aes_key)


print("\n===== SECURITY TESTING =====\n")


# S1: Modified ciphertext
modified_package = encrypted_package.copy()

ciphertext = bytearray(
    base64.b64decode(modified_package["ciphertext"])
)

ciphertext[0] ^= 1

modified_package["ciphertext"] = base64.b64encode(
    ciphertext
).decode()

try:
    decrypt_certificate(modified_package, aes_key)
    print("S1: FAILED")
except InvalidTag:
    print("S1: PASSED - Modified ciphertext rejected")


# S2: Incorrect authentication data
wrong_nonce_package = encrypted_package.copy()

wrong_nonce = bytearray(
    base64.b64decode(wrong_nonce_package["nonce"])
)

wrong_nonce[0] ^= 1

wrong_nonce_package["nonce"] = base64.b64encode(
    wrong_nonce
).decode()

try:
    decrypt_certificate(wrong_nonce_package, aes_key)
    print("S2: FAILED")
except InvalidTag:
    print("S2: PASSED - Modified nonce rejected")


# S3: Incorrect AES key
wrong_aes_key = AESGCM.generate_key(bit_length=256)

try:
    decrypt_certificate(encrypted_package, wrong_aes_key)
    print("S3: FAILED")
except InvalidTag:
    print("S3: PASSED - Incorrect AES key rejected")


# S4: Incorrect RSA private key
wrong_private_key = load_private_key("university")

try:
    wrong_private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    print("S4: FAILED")

except Exception:
    print("S4: PASSED - Incorrect RSA private key rejected")


# S5: Modified certificate
modified_certificate = certificate.copy()

modified_certificate["gpa"] = "4.0/4.00"

result = verify_certificate_signature(
    modified_certificate,
    signature
)

print(
    "S5:",
    "PASSED - Modified certificate rejected"
    if not result else "FAILED"
)


# S6: Incorrect university public key
# This test is implemented separately if a second
# university key pair is available.


print("\n===== TESTING COMPLETED =====")
