import json
import uuid
import base64

from datetime import datetime
from pathlib import Path

from cryptography_operations import (
    sign_certificate,
    encrypt_certificate,
    encrypt_aes_key
)


CERTIFICATES_DIR = Path("certificates")
RECEIVED_PACKAGES_DIR = Path("received_packages")


def create_certificate(student_name, student_id, degree, gpa, graduation_year):

    CERTIFICATES_DIR.mkdir(exist_ok=True)

    certificate_id = str(uuid.uuid4())

    certificate = {
        "certificate_id": certificate_id,
        "student_name": student_name,
        "student_id": student_id,
        "degree": degree,
        "gpa": gpa,
        "graduation_year": graduation_year,
        "university": "Lebanese International University",
        "issue_date": datetime.now().strftime("%Y-%m-%d")
    }

    certificate_json = json.dumps(
        certificate,
        indent=4,
        ensure_ascii=False
    )

    certificate_path = CERTIFICATES_DIR / f"{certificate_id}.json"

    with open(certificate_path, "w", encoding="utf-8") as file:
        file.write(certificate_json)

    print("Certificate created successfully!")
    print(f"Certificate ID: {certificate_id}")
    print(f"Saved at: {certificate_path}")

    return certificate


def issue_certificate(certificate):

    RECEIVED_PACKAGES_DIR.mkdir(exist_ok=True)

    # 1. Sign certificate using university private key
    signature = sign_certificate(certificate)

    print("\nDigital signature generated successfully!")

    # 2. Encrypt certificate and signature using AES-256-GCM
    encrypted_package, aes_key = encrypt_certificate(
        certificate,
        signature
    )

    print("Certificate encrypted using AES-256-GCM!")

    # 3. Encrypt AES key using student's RSA public key
    encrypted_aes_key = encrypt_aes_key(aes_key)

    print("AES key encrypted using RSA-OAEP!")

    # 4. Combine all encrypted components
    final_package = {
        "encrypted_aes_key": base64.b64encode(
            encrypted_aes_key
        ).decode("utf-8"),

        "nonce": encrypted_package["nonce"],

        "ciphertext": encrypted_package["ciphertext"]
    }

    # 5. Save final package
    certificate_id = certificate["certificate_id"]

    package_path = RECEIVED_PACKAGES_DIR / f"{certificate_id}.json"

    with open(package_path, "w", encoding="utf-8") as file:
        json.dump(final_package, file, indent=4)

    print("\nCertificate package prepared successfully!")
    print(f"Package saved at: {package_path}")

    return package_path


if __name__ == "__main__":

    # Create certificate
    certificate = create_certificate(
        student_name="Hussein Moussa",
        student_id="42130941",
        degree="Master of Science in Computer and Communication Engineering",
        gpa="3.8/4.00",
        graduation_year=2027
    )

    # Sign, encrypt and send certificate
    package_path = issue_certificate(certificate)

    print("\n===================================")
    print("CERTIFICATE ISSUANCE COMPLETED")
    print("===================================")
