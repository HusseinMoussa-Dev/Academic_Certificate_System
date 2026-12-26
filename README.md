### Academic Certificate Exchange and Verification System

## 1. Description

Desktop application that demonstrates the secure issuance, exchange, and verification of academic certificates using modern cryptographic techniques.

The application provides two main interfaces:

*University: Creates academic certificates, digitally signs them, encrypts them, and generates encrypted certificate packages.

*Student: Receive an encrypted package, decrypt it and verifies the certificate's digital signature.

## 2. Installation Requirements

- Python 3
- Tkinter (graphical user interface)
- `cryptography` library
- JSON for certificate and package serialization.
- `requirements.txt` listing the required packages



## 3.  Configuration

- Step 1: Clone the Repository & Enter it
`git clone https://github.com/HusseinMoussa-Dev/Academic_Certificate_System`
 `cd Academic_Certificate_System`

- Step 2: Create a Virtual Environment & Activate it
`python -m venv venv`
`venv\Scripts\activate`

- Step 3: Install Dependencies
`pip install -r requirements.txt`

- Step 4: Generate RSA Key Pairs
`python key_management.py`


## 4. Running the Application

`python main.py`

## 5.  Testing

- Hybrid encryption and decryption: `python test_hybrid_encryption.py`
- RSA key-pair validation:  `python test_keys.py`
- Security and tampering detection: `python test_security.py`


## Note: Never publish private keys
