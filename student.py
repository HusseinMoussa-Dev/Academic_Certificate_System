import json
import base64

from pathlib import Path

from cryptography.exceptions import InvalidTag

from cryptography_operations import (
    decrypt_aes_key,
    decrypt_certificate,
    verify_certificate_signature
)


RECEIVED_PACKAGES_DIR = Path("received_packages")


def receive_certificate(package_path):

    # 1. Load encrypted package
    with open(package_path, "r", encoding="utf-8") as file:
        encrypted_package = json.load(file)

    print("Encrypted certificate package received successfully!")

    # 2. Recover encrypted AES key
    encrypted_aes_key = base64.b64decode(
        encrypted_package["encrypted_aes_key"]
    )

    # 3. Decrypt AES key using student's private key
    aes_key = decrypt_aes_key(encrypted_aes_key)

    print("AES key recovered successfully!")

    # 4. Prepare encrypted certificate data
    certificate_package = {
        "nonce": encrypted_package["nonce"],
        "ciphertext": encrypted_package["ciphertext"]
    }

    # 5. Decrypt certificate using AES-256-GCM
    decrypted_payload = decrypt_certificate(
        certificate_package,
        aes_key
    )

    print("Certificate decrypted successfully!")

    # 6. Extract certificate and digital signature
    certificate = decrypted_payload["certificate"]

    signature = base64.b64decode(
        decrypted_payload["signature"]
    )

    # 7. Verify digital signature
    is_valid = verify_certificate_signature(
        certificate,
        signature
    )

    print("\n===================================")
    print("CERTIFICATE VERIFICATION RESULT")
    print("===================================")

    if is_valid:

        print("Certificate authenticity: VALID")
        print("Certificate integrity: VERIFIED")

        print("\nCertificate Information:")

        print(json.dumps(
            certificate,
            indent=4,
            ensure_ascii=False
        ))

        return True

    else:

        print("Certificate authenticity: INVALID")
        print("Certificate verification failed!")

        return False


def decrypt_certificate_for_testing(package_path):

    with open(package_path, "r", encoding="utf-8") as file:
        encrypted_package = json.load(file)

    # Recover AES key
    encrypted_aes_key = base64.b64decode(
        encrypted_package["encrypted_aes_key"]
    )

    aes_key = decrypt_aes_key(encrypted_aes_key)

    # Prepare encrypted certificate
    certificate_package = {
        "nonce": encrypted_package["nonce"],
        "ciphertext": encrypted_package["ciphertext"]
    }

    # Decrypt using AES-GCM
    decrypted_payload = decrypt_certificate(
        certificate_package,
        aes_key
    )

    # Extract certificate and original signature
    certificate = decrypted_payload["certificate"]

    signature = base64.b64decode(
        decrypted_payload["signature"]
    )

    return certificate, signature


def process_certificate_package(package_path):

    with open(package_path, "r", encoding="utf-8") as file:
        encrypted_package = json.load(file)

    # Recover AES key
    encrypted_aes_key = base64.b64decode(
        encrypted_package["encrypted_aes_key"]
    )

    aes_key = decrypt_aes_key(encrypted_aes_key)

    # Prepare encrypted certificate
    certificate_package = {
        "nonce": encrypted_package["nonce"],
        "ciphertext": encrypted_package["ciphertext"]
    }

    # Decrypt certificate
    decrypted_payload = decrypt_certificate(
        certificate_package,
        aes_key
    )

    certificate = decrypted_payload["certificate"]

    signature = base64.b64decode(
        decrypted_payload["signature"]
    )

    # Verify digital signature
    is_valid = verify_certificate_signature(
        certificate,
        signature
    )

    return is_valid, certificate


if __name__ == "__main__":

    package_files = list(RECEIVED_PACKAGES_DIR.glob("*.json"))

    if not package_files:

        print("No certificate packages found!")

    else:

        print("Available certificate packages:")

        for index, package in enumerate(package_files, start=1):
            print(f"{index}. {package.name}")

        choice = int(input("\nSelect a certificate package: "))

        if 1 <= choice <= len(package_files):

            selected_package = package_files[choice - 1]

            try:
                receive_certificate(selected_package)

            except InvalidTag:
                print("\nERROR: Certificate authentication failed!")
                print("The encrypted package may have been modified.")

            except Exception as error:
                print(f"\nERROR: Certificate processing failed: {error}")

        else:
            print("Invalid selection!")
