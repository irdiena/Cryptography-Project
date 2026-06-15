import hashlib
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

# AES requires a specific block size. It processes data in 16-byte chunks.
BLOCK_SIZE = 16 

def generate_key(secret_key_string):
    """Ensures a perfect 32-byte key length using hashing"""
    return hashlib.sha256(secret_key_string.encode('utf-8')).digest()

def encrypt_message(plaintext, secret_key_string):
    """
    Encrypts a plaintext string using AES-256 in CBC mode.
    """
    # Prepare the symmetric key and plaintext
    key = generate_key(secret_key_string)
    plaintext_bytes = plaintext.encode('utf-8')
    
    # Generate an Initialization Vector (IV)
    # Random 16-byte IV for CBC mode to ensure unique ciphertexts
    iv = get_random_bytes(BLOCK_SIZE)
    
    # Create the AES Cipher object
    cipher = AES.new(key, AES.MODE_CBC, iv)
    
    # Pad plaintext to fit AES block size (16 bytes)
    padded_data = pad(plaintext_bytes, BLOCK_SIZE)
    
    # Encrypt the padded data
    ciphertext_bytes = cipher.encrypt(padded_data)
    
    # Attach IV to the ciphertext for decryption.
    iv_and_ciphertext = iv + ciphertext_bytes
    
    # Convert to Base64 so it can be easily copied and pasted in the terminal
    return base64.b64encode(iv_and_ciphertext).decode('utf-8')

def decrypt_message(b64_ciphertext, secret_key_string):
    """
    Decrypts a Base64 encoded AES ciphertext and removes padding.
    """
    try:
        # Prepare the key and decode the Base64 ciphertext back to bytes
        key = generate_key(secret_key_string)
        iv_and_ciphertext = base64.b64decode(b64_ciphertext)
        
        # Extract IV (first 16 bytes) and the ciphertext.
        iv = iv_and_ciphertext[:BLOCK_SIZE]
        ciphertext_bytes = iv_and_ciphertext[BLOCK_SIZE:]
        
        # Create the AES Cipher object for decryption
        cipher = AES.new(key, AES.MODE_CBC, iv)
        
        # Decrypt the data (it will still have the padding attached)
        decrypted_padded_bytes = cipher.decrypt(ciphertext_bytes)
        
        # Unpad decrypted data; wrong key may cause padding error.
        decrypted_bytes = unpad(decrypted_padded_bytes, BLOCK_SIZE)
        
        # Return the original plaintext
        return decrypted_bytes.decode('utf-8')
        
    except ValueError:
        # This triggers if the key is wrong or data is tampered with (Padding Error)
        return "Cryptographic Exception: Invalid Key or Corrupted Ciphertext."
    except Exception:
        return "Error: Invalid ciphertext format. Please enter valid Base64 data."


# INTERACTIVE TERMINAL SYSTEM WITH LOOP
if __name__ == "__main__":
    
    while True:
        print("\n==========================================")
        print("      AES BLOCK CIPHER SYSTEM (CBC)       ")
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
            print(f"\n>>> CIPHERTEXT OUTPUT (Base64): {final_ciphertext}")
            input("\nPress Enter to return to the main menu...")
            
        elif choice == '2':
            print("\n[ DECRYPTION PROCESS ]")
            user_ciphertext = input("Enter the ciphertext you want to decrypt: ")
            decrypt_key = input("Enter the secret key to decrypt: ")
            
            final_decrypted_text = decrypt_message(user_ciphertext, decrypt_key)
            print(f"\n>>> DECRYPTION RESULT: {final_decrypted_text}")
            input("\nPress Enter to return to the main menu...")
            
        elif choice == '3':
            print("\nExiting the AES Block Cipher system. Goodbye!")
            break
            
        else:
            print("\nInvalid choice. Please type 1, 2, or 3.")