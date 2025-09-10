#!/usr/bin/env python3
"""
Secure Steganography CLI Application
Interactive command-line interface for AES-256-CBC encryption with LSB steganography
"""

import os
import sys
import getpass
from pathlib import Path
from dotenv import load_dotenv
from Secure import SecureSteganography
from aescbc import AESCBC
from utils import generate_encryption_key, generate_steganography_key


class SecureStegoCLI:
    def __init__(self):
        # Load environment variables from .env file
        try:
            load_dotenv()
        except:
            pass  # dotenv is optional
        
        self.encryption_key = None
        self.steganography_key = None
        self.secure_stego = None
        self.aes_cbc = AESCBC()
        
    def print_banner(self):
        """Print application banner"""
        print("=" * 60)
        print("🔒 SECURE STEGANOGRAPHY CLI")
        print("   AES-256-CBC Encryption + LSB Image Steganography")
        print("=" * 60)
        print()
    
    def print_menu(self):
        """Print main menu"""
        print("\n📋 MAIN MENU:")
        print("1. 🔑 Generate New Keys")
        print("2. 📂 Load Keys")
        print("3. 🔒 Encrypt Message")
        print("4. 🔓 Decrypt Message")
        print("5. 🖼️  Hide Message in Image")
        print("6. 🔍 Extract Message from Image")
        print("7. ℹ️  Show Current Status")
        print("8. ❌ Exit")
        print("-" * 40)
    
    def get_user_choice(self):
        """Get user menu choice"""
        while True:
            try:
                choice = input("Select option (1-8): ").strip()
                if choice in ['1', '2', '3', '4', '5', '6', '7', '8']:
                    return int(choice)
                else:
                    print("Invalid choice! Please select 1-8.")
            except (ValueError, KeyboardInterrupt):
                print("\nInvalid input! Please try again.")
    
    def generate_keys(self):
        """Generate new encryption and steganography keys"""
        print("\nGenerating New Keys")
        print("-" * 30)
        
        # Get output file
        output_file = input("Enter output file name (default: keys.env): ").strip()
        if not output_file:
            output_file = "keys.env"
        
        try:
            encryption_key = generate_encryption_key()
            stego_key = generate_steganography_key()
            
            key_content = f"""# Secure Steganography Keys
# Generated automatically - Keep secure!
AES_ENCRYPTION_KEY={encryption_key}
STEGO_KEY={stego_key}
"""
            
            with open(output_file, 'w') as f:
                f.write(key_content)
            
            # Set restrictive permissions on Unix systems
            try:
                os.chmod(output_file, 0o600)
            except:
                pass  # Windows doesn't support chmod
            
            print(f"Keys generated successfully!")
            print(f"Saved to: {output_file}")
            print(f"Encryption Key: {encryption_key[:16]}...{encryption_key[-16:]}")
            print(f"Steganography Key: {stego_key[:8]}...{stego_key[-8:]}")
            
        except Exception as e:
            print(f"Error generating keys: {e}")
    
    def load_keys(self):
        """Load keys from environment or file"""
        print("\nLoading Keys")
        print("-" * 20)
        print("Choose key source:")
        print("1. Environment variables")
        print("2. Key file")
        
        while True:
            choice = input("Select (1-2): ").strip()
            if choice in ['1', '2']:
                break
            print("Invalid choice! Select 1 or 2.")
        
        if choice == '1':
            # Load from environment
            self.encryption_key = os.getenv('AES_ENCRYPTION_KEY')
            self.steganography_key = os.getenv('STEGO_KEY')
            
            if not self.encryption_key or not self.steganography_key:
                print("Environment variables not found!")
                print("Set AES_ENCRYPTION_KEY and STEGO_KEY")
                return False
                
        else:
            # Load from file
            key_file = input("Enter key file path: ").strip()
            if not os.path.exists(key_file):
                print(f"Key file not found: {key_file}")
                return False
            
            try:
                with open(key_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith('AES_ENCRYPTION_KEY='):
                            self.encryption_key = line.split('=', 1)[1]
                        elif line.startswith('STEGO_KEY='):
                            self.steganography_key = line.split('=', 1)[1]
                            
            except Exception as e:
                print(f"Error reading key file: {e}")
                return False
        
        # Validate keys
        if not self.encryption_key or len(self.encryption_key) != 64:
            print("Invalid AES encryption key! Must be 64 hex characters.")
            return False
            
        if not self.steganography_key:
            print("Invalid steganography key!")
            return False
        
        # Initialize secure steganography
        try:
            self.secure_stego = SecureSteganography(self.encryption_key, self.steganography_key)
            print("Keys loaded successfully!")
            print(f"Encryption key: {self.encryption_key[:16]}...{self.encryption_key[-16:]}")
            print(f"Steganography key: {self.steganography_key[:8]}...{self.steganography_key[-8:]}")
            return True
            
        except Exception as e:
            print(f"Error initializing system: {e}")
            return False
    
    def encrypt_message(self):
        """Encrypt a message"""
        if not self.keys_loaded():
            return
            
        print("\nEncrypt Message")
        print("-" * 25)
        
        message = input("Enter message to encrypt: ").strip()
        if not message:
            print("Empty message!")
            return
        
        save_to_file = input("Save to file? (y/n, default: n): ").strip().lower()
        output_file = None
        
        if save_to_file == 'y':
            output_file = input("Enter output filename (default: encrypted.bin): ").strip()
            if not output_file:
                output_file = "encrypted.bin"
        
        try:
            # Generate IV and encrypt
            iv = self.secure_stego.generate_iv()
            encrypted_data = self.aes_cbc.encrypt(message, self.encryption_key, iv)
            combined = bytes.fromhex(iv) + encrypted_data
            
            if output_file:
                with open(output_file, 'wb') as f:
                    f.write(combined)
                print(f"Message encrypted and saved to {output_file}")
            else:
                print(f"Encrypted data (hex): {combined.hex()}")
            
            print(f"IV used: {iv}")
            print(f"Original length: {len(message)} chars")
            print(f"Encrypted length: {len(combined)} bytes")
            
        except Exception as e:
            print(f"Encryption failed: {e}")
    
    def decrypt_message(self):
        """Decrypt a message"""
        if not self.keys_loaded():
            return
            
        print("\nDecrypt Message")
        print("-" * 25)
        print("Choose input source:")
        print("1. File")
        print("2. Hex string")
        
        while True:
            choice = input("Select (1-2): ").strip()
            if choice in ['1', '2']:
                break
            print("Invalid choice! Select 1 or 2.")
        
        try:
            if choice == '1':
                file_path = input("Enter encrypted file path: ").strip()
                if not os.path.exists(file_path):
                    print(f"File not found: {file_path}")
                    return
                
                with open(file_path, 'rb') as f:
                    combined_data = f.read()
                print(f"Reading from file: {file_path}")
                
            else:
                hex_string = input("Enter hex string: ").strip()
                combined_data = bytes.fromhex(hex_string)
                print("Processing hex string")
            
            # Decrypt
            if len(combined_data) < 16:
                print("Invalid encrypted data - too short")
                return
                
            iv = combined_data[:16].hex()
            encrypted_data = combined_data[16:]
            
            decrypted_message = self.aes_cbc.decrypt(encrypted_data, self.encryption_key, iv)
            
            print(f"Message decrypted successfully!")
            print(f"IV used: {iv}")
            print(f"Decrypted message: {decrypted_message}")
            
        except Exception as e:
            print(f"Decryption failed: {e}")
    
    def hide_message_in_image(self):
        """Hide encrypted message in image"""
        if not self.keys_loaded():
            return
            
        print("\nHide Message in Image")
        print("-" * 30)
        
        message = input("Enter message to hide: ").strip()
        if not message:
            print("Empty message!")
            return
        
        cover_image = input("Enter cover image path: ").strip()
        
        # Try to resolve the cover image path
        if not os.path.exists(cover_image):
            # Try relative to current directory
            current_dir = os.getcwd()
            print(f"Current directory: {current_dir}")
            print(f"Looking for image: {cover_image}")
            
            # Try parent directory if we're in AES subdirectory
            if os.path.basename(current_dir) == 'AES':
                parent_dir = os.path.dirname(current_dir)
                parent_path = os.path.join(parent_dir, cover_image)
                if os.path.exists(parent_path):
                    cover_image = parent_path
                    print(f"Found image in parent directory: {cover_image}")
                else:
                    print(f"Cover image not found in current or parent directory")
                    print(f"   Tried: {cover_image}")
                    print(f"   Tried: {parent_path}")
                    return
            else:
                print(f"Cover image not found: {cover_image}")
                return
        
        output_image = input("Enter output image path (default: stego_image.png): ").strip()
        if not output_image:
            output_image = "stego_image.png"
        
        # Ensure output uses PNG format for better steganography results
        if not output_image.lower().endswith('.png'):
            print("Note: Using PNG format is recommended for steganography to avoid JPEG compression artifacts.")
            use_png = input("Convert output to PNG format? (y/n, default: y): ").strip().lower()
            if use_png != 'n':
                output_image = output_image.rsplit('.', 1)[0] + '.png'
                print(f"Output will be saved as: {output_image}")
        
        # Ensure output path is absolute or relative to current directory
        if not os.path.isabs(output_image):
            # If we're in AES subdirectory, save output to parent directory by default
            if os.path.basename(os.getcwd()) == 'AES':
                parent_dir = os.path.dirname(os.getcwd())
                output_image = os.path.join(parent_dir, output_image)
                print(f"Output will be saved to parent directory: {output_image}")
            else:
                output_image = os.path.join(os.getcwd(), output_image)
        
        try:
            print(f"Encrypting and hiding message...")
            print(f"Input image: {cover_image}")
            print(f"Output will be saved to: {output_image}")
            
            result = self.secure_stego.hide_message(message, cover_image, output_image)
            
            # Check if output file was created
            if os.path.exists(output_image):
                print(f"Message hidden successfully!")
                print(f"Cover image: {cover_image}")
                print(f"Output image: {output_image}")
                print(f"Message length: {len(message)} characters")
                print(f"Output file size: {os.path.getsize(output_image)} bytes")
            else:
                print(f"Operation completed but output file not found at: {output_image}")
                print(f"   Current directory: {os.getcwd()}")
                print(f"   Check if file was created elsewhere")
            
        except Exception as e:
            print(f"Failed to hide message: {e}")
    
    def extract_message_from_image(self):
        """Extract message from steganographic image"""
        if not self.keys_loaded():
            return
            
        print("\nExtract Message from Image")
        print("-" * 35)
        
        stego_image = input("Enter steganographic image path: ").strip()
        
        # Try to resolve the stego image path
        if not os.path.exists(stego_image):
            # Try relative to current directory
            current_dir = os.getcwd()
            print(f"Current directory: {current_dir}")
            print(f"Looking for image: {stego_image}")
            
            # Try parent directory if we're in AES subdirectory
            if os.path.basename(current_dir) == 'AES':
                parent_dir = os.path.dirname(current_dir)
                parent_path = os.path.join(parent_dir, stego_image)
                if os.path.exists(parent_path):
                    stego_image = parent_path
                    print(f"Found image in parent directory: {stego_image}")
                else:
                    print(f"Image not found in current or parent directory")
                    print(f"   Tried: {stego_image}")
                    print(f"   Tried: {parent_path}")
                    return
            else:
                print(f"Image not found: {stego_image}")
                return
        
        try:
            print(f"Extracting and decrypting message...")
            message = self.secure_stego.extract_message(stego_image)
            
            print(f"Message extracted successfully!")
            print(f"Source image: {stego_image}")
            print(f"Extracted message: {message}")
            print(f"Message length: {len(message)} characters")
            
        except Exception as e:
            print(f"Failed to extract message: {e}")
    
    def show_status(self):
        """Show current system status"""
        print("\nSystem Status")
        print("-" * 20)
        
        if self.encryption_key:
            print(f"Encryption Key: {self.encryption_key[:16]}...{self.encryption_key[-16:]}")
        else:
            print("Encryption Key: Not loaded")
            
        if self.steganography_key:
            print(f"Steganography Key: {self.steganography_key[:8]}...{self.steganography_key[-8:]}")
        else:
            print("Steganography Key: Not loaded")
            
        if self.secure_stego:
            print("System: Ready for operations")
        else:
            print("System: Keys not loaded - use option 2 to load keys")
            
        print(f"Current directory: {os.getcwd()}")
    
    def keys_loaded(self):
        """Check if keys are loaded"""
        if not self.encryption_key or not self.steganography_key:
            print("Keys not loaded! Please load keys first (option 2)")
            return False
        return True
    
    def run(self):
        """Main application loop"""
        self.print_banner()
        
        while True:
            try:
                self.print_menu()
                choice = self.get_user_choice()
                
                if choice == 1:
                    self.generate_keys()
                elif choice == 2:
                    self.load_keys()
                elif choice == 3:
                    self.encrypt_message()
                elif choice == 4:
                    self.decrypt_message()
                elif choice == 5:
                    self.hide_message_in_image()
                elif choice == 6:
                    self.extract_message_from_image()
                elif choice == 7:
                    self.show_status()
                elif choice == 8:
                    print("\nGoodbye! Stay secure!")
                    break
                
                # Pause before showing menu again
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! Stay secure!")
                break
            except Exception as e:
                print(f"\nUnexpected error: {e}")
                input("Press Enter to continue...")


def main():
    """Entry point"""
    try:
        cli = SecureStegoCLI()
        cli.run()
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()