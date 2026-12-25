from key_management import load_private_key, load_public_key


def test_key_pair(entity_name):

    private_key = load_private_key(entity_name)
    public_key = load_public_key(entity_name)

    # Derive public key from the loaded private key
    derived_public_key = private_key.public_key()

    # Compare the two public keys
    if derived_public_key.public_numbers() == public_key.public_numbers():
        print(f"{entity_name.capitalize()} key pair: VALID")
    else:
        print(f"{entity_name.capitalize()} key pair: INVALID")


if __name__ == "__main__":

    test_key_pair("university")
    test_key_pair("student")
