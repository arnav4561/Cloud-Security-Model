# crypto_utils.py

import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# We'll use AES (Advanced Encryption Standard) with a 256-bit key.
# This is a strong, industry-standard symmetric encryption algorithm.
KEY_SIZE_BYTES = 32  # 32 bytes = 256 bits
IV_SIZE_BYTES = 16   # AES block size is 128 bits, so IV is 16 bytes

def generate_key():
    """
    Generates a cryptographically secure 256-bit key for AES.
    
    Returns:
        bytes: A 32-byte key.
    """
    # os.urandom provides secure random bytes suitable for cryptographic use.
    return os.urandom(KEY_SIZE_BYTES)

def encrypt_file(key, input_filename, output_filename):
    """
    Encrypts a file using AES-256 in CFB mode.

    Args:
        key (bytes): The 32-byte encryption key.
        input_filename (str): Path to the file to encrypt.
        output_filename (str): Path to write the encrypted file to.
    """
    # Generate a random Initialization Vector (IV). The IV ensures that
    # encrypting the same data twice results in different ciphertexts.
    # It is not a secret and is prepended to the ciphertext for use during decryption.
    iv = os.urandom(IV_SIZE_BYTES)
    
    # Create an AES cipher object using the key and IV.
    cipher = Cipher(algorithms.AES(key), mode=modes.CFB(iv), backend=default_backend())
    encryptor = cipher.encryptor()

    with open(input_filename, 'rb') as f_in, open(output_filename, 'wb') as f_out:
        # First, write the IV to the output file. We'll need it for decryption.
        f_out.write(iv)
        
        # Read the plaintext, encrypt it, and write the resulting ciphertext.
        plaintext = f_in.read()
        ciphertext = encryptor.update(plaintext) + encryptor.finalize()
        f_out.write(ciphertext)
    print(f"✅ File '{input_filename}' encrypted to '{output_filename}'.")

def decrypt_file(key, input_filename, output_filename):
    """
    Decrypts a file that was encrypted using our encrypt_file function.

    Args:
        key (bytes): The 32-byte encryption key used for encryption.
        input_filename (str): Path to the encrypted file.
        output_filename (str): Path to write the decrypted plaintext file to.
    """
    with open(input_filename, 'rb') as f_in:
        # First, read the IV from the beginning of the file.
        iv = f_in.read(IV_SIZE_BYTES)
        
        # The rest of the file is the ciphertext.
        ciphertext = f_in.read()

    # Create a matching cipher object to decrypt the data.
    cipher = Cipher(algorithms.AES(key), mode=modes.CFB(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    
    # Decrypt the data and write the original plaintext to the output file.
    decrypted_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

    with open(output_filename, 'wb') as f_out:
        f_out.write(decrypted_plaintext)
    print(f"✅ File '{input_filename}' decrypted to '{output_filename}'.")


# This block allows you to test the functions by running "python crypto_utils.py"
if __name__ == '__main__':
    # --- Test Workflow ---
    
    # 1. Create a dummy file to test with.
    dummy_file = 'sample_data.txt'
    with open(dummy_file, 'w') as f:
        f.write("This is a secret document for the research project.")
    print(f"Created dummy file: '{dummy_file}'")

    # 2. Define filenames for the encrypted and decrypted versions.
    encrypted_file = 'sample_data.encrypted'
    decrypted_file = 'sample_data.decrypted.txt'

    # 3. Generate a secret key. In our final system, this key will be managed securely.
    secret_key = generate_key()
    print(f"Generated a {len(secret_key)*8}-bit secret key.")

    # 4. Encrypt the original file.
    encrypt_file(secret_key, dummy_file, encrypted_file)

    # 5. Decrypt the encrypted file.
    decrypt_file(secret_key, encrypted_file, decrypted_file)

    # 6. Verify that the decrypted content matches the original.
    with open(dummy_file, 'r') as f1, open(decrypted_file, 'r') as f2:
        original_content = f1.read()
        decrypted_content = f2.read()
        assert original_content == decrypted_content
        print("\n🎉 Verification successful! The decrypted content matches the original.")