import os
from LSBS import LSBSteganography
from aescbc import AESCBC


class SecureSteganography:
    def __init__(self, encryption_key, steganography_key):
        """Initialize with encryption key (64 hex chars for AES-256) and steganography key"""
        if len(encryption_key) != 64:
            raise ValueError("Encryption key must be 64 hex characters (256 bits)")
        
        self.encryption_key = encryption_key
        self.steganography_key = steganography_key
        self.aes_cbc = AESCBC()
        self.stego = LSBSteganography(steganography_key)

    def generate_iv(self):
        """Generate random 128-bit IV"""
        iv_bytes = os.urandom(16)
        return iv_bytes.hex()

    def hide_message(self, message, image_path, output_path):
        """Encrypt message and hide in image"""
        try:
            print(f"Debug: Starting hide operation...")
            print(f"Debug: Message: '{message}' ({len(message)} chars)")
            
            # Generate random IV
            iv = self.generate_iv()
            print(f"Debug: Generated IV: {iv}")
            
            # Encrypt message
            print(f"Debug: Encrypting message...")
            encrypted_data = self.aes_cbc.encrypt(message, self.encryption_key, iv)
            print(f"Debug: Encrypted data length: {len(encrypted_data)} bytes")
            
            # Combine IV and encrypted data
            combined_data = bytes.fromhex(iv) + encrypted_data
            print(f"Debug: Combined data length: {len(combined_data)} bytes")
            
            # Hide in image
            print(f"Debug: Hiding in image...")
            result = self.stego.hide_data(image_path, combined_data, output_path)
            
            print(f"Message encrypted and hidden successfully!")
            print(f"IV used: {iv}")
            return result
            
        except Exception as e:
            print(f"Error in hide_message: {e}")
            return f"Error: {str(e)}"

    def extract_message(self, image_path):
        """Extract and decrypt hidden message"""
        try:
            print(f"Debug: Starting extract operation...")
            
            # Extract hidden data
            print(f"Debug: Extracting data from image...")
            combined_data = self.stego.extract_data(image_path)
            print(f"Debug: Extracted combined data length: {len(combined_data)} bytes")
            
            if len(combined_data) < 16:
                raise ValueError("Extracted data too short - missing IV")
            
            # Split IV and encrypted data
            iv = combined_data[:16].hex()
            encrypted_data = combined_data[16:]
            
            print(f"Debug: IV: {iv}")
            print(f"Debug: Encrypted data length: {len(encrypted_data)} bytes")
            
            # Decrypt message
            print(f"Debug: Decrypting message...")
            decrypted_message = self.aes_cbc.decrypt(encrypted_data, self.encryption_key, iv)
            
            print(f"Message extracted and decrypted successfully!")
            print(f"IV used: {iv}")
            return decrypted_message
            
        except Exception as e:
            print(f"Error in extract_message: {e}")
            return f"Error: {str(e)}"
