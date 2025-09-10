# LSBS.py - Simple LSB Steganography
from PIL import Image
import os

class LSBSteganography:
    def __init__(self, stego_key=None):
        """Initialize LSB steganography. Key parameter kept for compatibility but not used in this simple version."""
        self.stego_key = stego_key
    
    def genData(self, data):
        """Converts input bytes into a list of 8-bit binary strings."""
        return [format(byte, '08b') for byte in data]
    
    def modPix(self, pix, data):
        """Modifies pixel values to encode the binary data."""
        datalist = self.genData(data)
        lendata = len(datalist)
        imdata = iter(pix)
        
        for i in range(lendata):
            # Get 9 pixel values (3 pixels × 3 RGB values each)
            pixels = []
            try:
                pixels.extend(next(imdata)[:3])  # First pixel RGB
                pixels.extend(next(imdata)[:3])  # Second pixel RGB  
                pixels.extend(next(imdata)[:3])  # Third pixel RGB
            except StopIteration:
                raise ValueError("Image too small to hide all data")
            
            # Modify first 8 pixel values based on binary data
            for j in range(8):
                if datalist[i][j] == '0' and pixels[j] % 2 != 0:
                    pixels[j] -= 1
                elif datalist[i][j] == '1' and pixels[j] % 2 == 0:
                    if pixels[j] != 0:
                        pixels[j] -= 1
                    else:
                        pixels[j] += 1
            
            # Set termination flag (9th pixel value)
            if i == lendata - 1:
                pixels[8] |= 1  # Make odd (stop flag)
            else:
                pixels[8] &= ~1  # Make even (continue flag)
            
            yield tuple(pixels[:3])
            yield tuple(pixels[3:6])
            yield tuple(pixels[6:9])
    
    def encode_enc(self, newimg, data):
        """Encodes the modified pixel data into the new image."""
        w = newimg.size[0]
        x, y = 0, 0
        
        for pixel in self.modPix(newimg.getdata(), data):
            newimg.putpixel((x, y), pixel)
            if x == w - 1:
                x = 0
                y += 1
            else:
                x += 1
    
    def hide_data(self, image_path, data, output_path):
        """Hide binary data in image using LSB steganography"""
        try:
            print(f"Debug: Loading image from {image_path}")
            image = Image.open(image_path, 'r')
            
            if not data:
                raise ValueError("Data is empty")
            
            print(f"Debug: Data length: {len(data)} bytes")
            print(f"Debug: Image size: {image.size}")
            print(f"Debug: Original image format: {image.format}")
            
            # Check if image is large enough
            max_data_size = (image.size[0] * image.size[1]) // 3  # 3 pixels per byte
            if len(data) > max_data_size:
                raise ValueError(f"Image too small. Can hide {max_data_size} bytes, got {len(data)} bytes")
            
            newimg = image.copy()
            self.encode_enc(newimg, data)
            
            print(f"Debug: Saving to {output_path}")
            # Get format from output path extension
            format_ext = output_path.split(".")[-1].upper()
            if format_ext == 'JPG':
                format_ext = 'JPEG'
                print(f"Debug: WARNING: Saving as JPEG may cause data loss due to compression!")
                print(f"Debug: Consider using PNG format for better steganography results.")
            
            newimg.save(output_path, format_ext)
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"Debug: File successfully created: {output_path}")
                print(f"Debug: File size: {file_size} bytes")
                return f"Data hidden successfully in {output_path}"
            else:
                return f"Error: Failed to create output file"
                
        except Exception as e:
            print(f"Error hiding data: {e}")
            return f"Error hiding data: {str(e)}"
    
    def extract_data(self, image_path):
        """Decode hidden data from an image."""
        try:
            print(f"Debug: Loading image from {image_path}")
            image = Image.open(image_path, 'r')
            imgdata = iter(image.getdata())
            data = bytearray()
            
            print(f"Debug: Extracting data...")
            byte_count = 0
            
            while True:
                try:
                    # Get 9 pixel values (3 pixels × 3 RGB values each)
                    pixels = []
                    pixels.extend(next(imgdata)[:3])  # First pixel RGB
                    pixels.extend(next(imgdata)[:3])  # Second pixel RGB
                    pixels.extend(next(imgdata)[:3])  # Third pixel RGB
                    
                    # Extract 8 bits from first 8 pixel values
                    binstr = ''.join(['1' if pixels[i] % 2 else '0' for i in range(8)])
                    byte_value = int(binstr, 2)
                    data.append(byte_value)
                    byte_count += 1
                    
                    # Check termination flag (9th pixel value)
                    termination_flag = pixels[8] % 2
                    print(f"Debug: Byte {byte_count}: {byte_value} (0x{byte_value:02x}), termination flag: {termination_flag}")
                    
                    if termination_flag != 0:  # Odd means stop
                        print(f"Debug: Termination flag detected, stopping extraction")
                        break
                        
                except StopIteration:
                    print(f"Debug: Reached end of image data")
                    break
            
            print(f"Debug: Extracted {len(data)} bytes")
            return bytes(data)
            
        except Exception as e:
            print(f"Error extracting data: {e}")
            raise Exception(f"Failed to extract data: {str(e)}")

