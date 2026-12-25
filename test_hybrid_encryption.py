import base64

from cryptography_operations import (
    sign_certificate,
    encrypt_certificate,
    decrypt_certificate,
    encrypt_aes_key,
    decrypt_aes_key,
    verify_certificate_signature
)

# Sample certificate
certificate = {
    "certificate_id": "TEST-002",
    "student_name": "Hussein Moussa",
    "student_id": "42130941",
    "degree": "MSc Computer and Communication Engineering",
    "gpa": "3.8/4.00",
    "graduation_year": 2027,
    "university": "Lebanese International University",
    "issue_date": "2026-12-24"
}

# 1. University signs the certificate
signature = sign_certificate(certificate)

print("1. Certificate signed successfully!")

# 2. University encrypts certificate using AES-256-GCM
encrypted_package, aes_key = encrypt_certificate(
    certificate,
    signature
)

print("2. Certificate encrypted using AES-256-GCM!")

# 3. University encrypts AES key using student's public key
encrypted_aes_key = encrypt_aes_key(aes_key)

print("3. AES key encrypted using RSA-OAEP!")

# 4. Student decrypts AES key using private key
recovered_aes_key = decrypt_aes_key(encrypted_aes_key)

print("4. AES key recovered successfully!")

# 5. Student decrypts certificate
decrypted_payload = decrypt_certificate(
    encrypted_package,
    recovered_aes_key
)

print("5. Certificate decrypted successfully!")

# 6. Recover digital signature
decrypted_signature = base64.b64decode(
    decrypted_payload["signature"]
)

# 7. Verify certificate authenticity
verification = verify_certificate_signature(
    decrypted_payload["certificate"],
    decrypted_signature
)

print("6. Digital signature verification:", verification)

# 8. Verify AES key recovery
print(
    "7. AES key recovery verification:",
    aes_key == recovered_aes_key
)
