import cv2
import numpy as np
from stego.encryption import encrypt_message, decrypt_message

def byte_to_bin(data: bytes):
    return ''.join(format(byte, '08b') for byte in data)

def bin_to_byte(binstr: str):
    all_bytes = [binstr[i:i+8] for i in range(0,len(binstr), 8)]
    return bytes(int(byte,2) for byte in all_bytes)

def embed_LSB(cover_image_path: str, message:str, password:str, output_path="stego_image.png"):

    #encrypt mess
    salt, nonce, ciphertext = encrypt_message(message, password)

    data = salt+nonce+ciphertext
    bin_data = byte_to_bin(data)
    bin_data += '1111111111111110'  # Delimiter

    #image
    img = cv2.imread(cover_image_path)
    if img is None:
        raise ValueError("Image path incorrect.")
    
    idx = 0
    for row in img:
        for pix in row:
            for n in range(3): #B,G,R
                if idx < len(bin_data):
                    pix[n] = int(format(pix[n], '08b')[:-1] + bin_data[idx], 2)
                    idx += 1
    cv2.imwrite(output_path, img)
    print(f"Message embedded at {output_path}")


def extract_LSB(stego_img_pth: str, password: str):
    
    img = cv2.imread(stego_img_pth)
    bin_data = ""
    
    for row in img:
        for pix in row:
            for n in range(3):
                bin_data += format(pix[n], '08b')[-1]

    #find delimiter & truncate
    deli_idx = bin_data.find('1111111111111110')
    if deli_idx == -1:
        raise ValueError("Delimeter not found.")
    
    bin_data = bin_data[:deli_idx]
    all_bytes = bin_to_byte(bin_data)

    salt = all_bytes[:16]
    nonce = all_bytes[16:28]
    ciph_text = all_bytes[28:]

    return decrypt_message(salt, nonce, ciph_text, password)

if __name__ == "__main__":
    cover_img = "data/sample_cover.png"
    secret_msg = "This is a top secret!"
    pwd = "StrongPassword123"
    
    embed_LSB(cover_img, secret_msg, pwd, "data/stego_image.png")
    
    extracted_msg = extract_LSB("data/stego_image.png", pwd)
    print("Extracted message:", extracted_msg)