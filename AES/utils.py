"""
Utility functions for key generation
"""
import os
import secrets
import string


def generate_encryption_key():
    """Generate a 256-bit AES encryption key (64 hex characters)"""
    key_bytes = os.urandom(32)  # 32 bytes = 256 bits
    return key_bytes.hex()


def generate_steganography_key():
    """Generate a steganography key"""
    # Generate a random string for steganography key
    length = 32
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))


def hex_to_bytes(hex_string):
    """Convert hex string to bytes"""
    return bytes.fromhex(hex_string)


def bytes_to_hex(byte_data):
    """Convert bytes to hex string"""
    return byte_data.hex()


def validate_hex_key(key, expected_length):
    """Validate that a key is a valid hex string of expected length"""
    if not isinstance(key, str):
        return False
    
    if len(key) != expected_length:
        return False
    
    try:
        bytes.fromhex(key)
        return True
    except ValueError:
        return False