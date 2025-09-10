import os

from aes_chiper import PKCS7, Aes

class AESCBC:
    def __init__(self):
        self.aes = Aes()
        
    def encrypt(self, plaintext, key, iv):
        """Encrypt using AES-256-CBC"""
        # Pad plaintext
        padded_data = PKCS7.pad(plaintext.encode('utf-8'))
        # Generate round keys
        roundKeys = self.aes.keyExpansion(key)
        # Initialize
        previous_block = [int(iv[i:i+2], 16) for i in range(0, 32, 2)]
        ciphertext = []
        
        # Process each block
        for i in range(0, len(padded_data), 16):
            block = list(padded_data[i:i+16])
            # XOR with previous ciphertext block (CBC mode)
            for j in range(16):
                block[j] ^= previous_block[j]
            
            # Encrypt block
            encrypted_block = self.aes.encryptBlock(block, roundKeys)
            ciphertext.extend(encrypted_block)
            previous_block = list(encrypted_block)
            
        return bytes(ciphertext)

    def decrypt(self, ciphertext, key, iv):
        """Decrypt using AES-256-CBC"""
        # Generate round keys
        roundKeys = self.aes.keyExpansion(key)
        # Initialize
        previous_block = [int(iv[i:i+2], 16) for i in range(0, 32, 2)]
        plaintext = []
        
        # Process each block
        for i in range(0, len(ciphertext), 16):
            block = list(ciphertext[i:i+16])
            current_cipher_block = block[:]
            
            # Decrypt block
            decrypted_block = self.aes.decryptBlock(block, roundKeys)
            
            # XOR with previous ciphertext block (CBC mode)
            for j in range(16):
                decrypted_block[j] ^= previous_block[j]
                
            plaintext.extend(decrypted_block)
            previous_block = current_cipher_block
        
        # Remove padding and decode
        unpadded_data = PKCS7.unpad(bytes(plaintext))
        return unpadded_data.decode('utf-8')


