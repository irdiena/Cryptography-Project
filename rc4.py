# MAGIC_HEADER acts as a secret cryptographic canary
# It helps verify if decryption was successful using the correct key
MAGIC_HEADER = "SECURE_MSG:"

def ksa(key_bytes):
    """Key-Scheduling Algorithm (KSA)"""
    # Initialize the State Vector array with values from 0 to 255
    S = list(range(256))
    j = 0

    # Scramble the state array using the bytes of the user-supplied key
    for i in range(256):
        # Deterministically update index j based on state value and key byte
        j = (j + S[i] + key_bytes[i % len(key_bytes)]) % 256
        # Swap the elements at positions i and j to complete the permutation step
        S[i], S[j] = S[j], S[i]
    return S

def prga(S, data_length):
    """Pseudo-Random Generation Algorithm (PRGA)"""
    i = 0
    j = 0
    keystream = []

    # Generate one pseudo-random byte for each byte of the target data
    for _ in range(data_length):
        # Increment index i sequentially around the 256-byte array boundary
        i = (i + 1) % 256
        # Update index j pseudo-randomly using the state value at index i
        j = (j + S[i]) % 256
        # Swap the state values at positions i and j to maintain continuous entropy
        S[i], S[j] = S[j], S[i]
        # Select the byte index from the state vector to emit as part of the keystream
        K = S[(S[i] + S[j]) % 256]
        keystream.append(K)
    return keystream


def rc4_core(data_bytes, key_string):
    """Core RC4 Logic"""
    # Encode user plaintext key string into raw bytes
    key_bytes = key_string.encode('utf-8')
    # Initialize state vector S via KSA
    S = ksa(key_bytes)
    # Generate a matching length of keystream bytes via PRGA
    keystream = prga(S, len(data_bytes))
    
    # Execute bitwise XOR between data bytes and keystream bytes
    output_bytes = bytearray()
    for i in range(len(data_bytes)):
        output_bytes.append(data_bytes[i] ^ keystream[i])
    return output_bytes

def encrypt_message(plaintext, secret_key):
    """Encrypts plaintext and returns Hexadecimal Ciphertext"""
    # Prepend verification canary to structural content
    secured_text = MAGIC_HEADER + plaintext
    data_bytes = secured_text.encode('utf-8')
    # Execute core encryption
    cipher_bytes = rc4_core(data_bytes, secret_key)
    # Return formatted hex output for clean database or string management
    return cipher_bytes.hex()

def decrypt_message(ciphertext_hex, secret_key):
    """Decrypts Hexadecimal Ciphertext and verifies the key"""
    try:
        # Revert hex representation back to raw bytes
        cipher_bytes = bytes.fromhex(ciphertext_hex)
        # Process bytes through core RC4 engine (XOR operation is perfectly symmetric)
        decrypted_bytes = rc4_core(cipher_bytes, secret_key)
        decrypted_text = decrypted_bytes.decode('utf-8', errors='ignore')
        
        # Check if the secret verification header is perfectly intact
        if decrypted_text.startswith(MAGIC_HEADER):
            # Extract and return original message asset, shedding the verification header
            return decrypted_text[len(MAGIC_HEADER):]
        else:
            # Trigger custom warning if structural canary is deformed (wrong key)
            return "Cryptographic Exception: Invalid Key or Corrupted Ciphertext."
            
    except ValueError:
        return "Error: Invalid ciphertext format. Please enter valid Hex data."

# INTERACTIVE TERMINAL SYSTEM WITH LOOP
if __name__ == "__main__":
    
    # The 'while True' loop keeps the program running forever until 'break' is called
    while True:
        print("\n==========================================")
        print("      RC4 STREAM CIPHER SYSTEM            ")
        print("==========================================")
        print("1. Encrypt a message")
        print("2. Decrypt a message")
        print("3. Exit Program")
        print("==========================================")
        
        choice = input("Select an option (1/2/3): ")
        
        if choice == '1':
            print("\n[ ENCRYPTION PROCESS ]")
            user_plaintext = input("Enter the plaintext to encrypt: ")
            encrypt_key = input("Enter the secret key for encryption: ")
            
            final_ciphertext = encrypt_message(user_plaintext, encrypt_key)
            print(f"\n>>> CIPHERTEXT OUTPUT: {final_ciphertext}")
            input("\nPress Enter to return to the main menu...")
            
        elif choice == '2':
            print("\n[ DECRYPTION PROCESS ]")
            user_ciphertext = input("Enter the ciphertext you want to decrypt: ")
            decrypt_key = input("Enter the secret key to decrypt: ")
            
            final_decrypted_text = decrypt_message(user_ciphertext, decrypt_key)
            print(f"\n>>> DECRYPTION RESULT: {final_decrypted_text}")
            input("\nPress Enter to return to the main menu...")
            
        elif choice == '3':
            print("\nExiting the RC4 Stream Cipher system. Goodbye!")
            break  # This breaks the loop and safely shuts down the program
            
        else:
            print("\nInvalid choice. Please type 1, 2, or 3.")