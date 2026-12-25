import json
import os
import base64

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from key_management import load_private_key, load_public_key


def serialize_certificate(certificate):
    """
    Convert certificate data into a consistent byte representation.
    """

    certificate_json = json.dumps(
        certificate,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return certificate_json.encode("utf-8")


def sign_certificate(certificate):
    """
    Sign certificate data using the university's RSA private key.
    """

    private_key = load_private_key("university")

    # Convert certificate into bytes
    certificate_bytes = serialize_certificate(certificate)

    # Generate digital signature
    signature = private_key.sign(
        certificate_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return signature


def verify_certificate_signature(certificate, signature):
    """
    Verify a certificate's digital signature using the university's public key.
    """

    public_key = load_public_key("university")

    certificate_bytes = serialize_certificate(certificate)

    try:
        public_key.verify(
            signature,
            certificate_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except InvalidSignature:
        return False


def encrypt_certificate(certificate, signature):
    """
    Encrypt a certificate and its digital signature using AES-256-GCM.
    """

    # Generate a random 256-bit AES key
    aes_key = AESGCM.generate_key(bit_length=256)

    # Generate a random 96-bit nonce
    nonce = os.urandom(12)

    # Prepare certificate and signature together
    payload = {
        "certificate": certificate,
        "signature": base64.b64encode(signature).decode("utf-8")
    }

    # Convert payload into bytes
    plaintext = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False
    ).encode("utf-8")

    # Encrypt using AES-256-GCM
    aesgcm = AESGCM(aes_key)

    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext,
        None
    )

    # Prepare encrypted package
    encrypted_package = {
        "nonce": base64.b64encode(nonce).decode("utf-8"),
        "ciphertext": base64.b64encode(ciphertext).decode("utf-8")
    }

    return encrypted_package, aes_key


def decrypt_certificate(encrypted_package, aes_key):
    """
    Decrypt an AES-256-GCM encrypted certificate package.
    """

    # Decode nonce and ciphertext
    nonce = base64.b64decode(encrypted_package["nonce"])
    ciphertext = base64.b64decode(encrypted_package["ciphertext"])

    # Decrypt using AES-256-GCM
    aesgcm = AESGCM(aes_key)

    plaintext = aesgcm.decrypt(
        nonce,
        ciphertext,
        None
    )

    # Convert decrypted bytes back into JSON
    payload = json.loads(plaintext.decode("utf-8"))

    return payload


def encrypt_aes_key(aes_key):
    """
    Encrypt the AES key using the student's RSA public key.
    """

    public_key = load_public_key("student")

    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    return encrypted_key


def decrypt_aes_key(encrypted_key):
    """
    Decrypt the AES key using the student's RSA private key.
    """

    private_key = load_private_key("student")

    aes_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    return aes_key
