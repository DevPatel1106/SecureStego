import cv2
import numpy as np
import zlib
import os
from stego.encryption import encrypt_message, decrypt_message

# ---------------- Helper Functions ----------------

def bytes_to_bin_str(data: bytes) -> str:
    """Convert bytes to binary string (8 bits per byte)"""
    return ''.join(f'{byte:08b}' for byte in data)

def bin_str_to_bytes(bin_str: str) -> bytes:
    """Convert binary string back to bytes"""
    if len(bin_str) % 8 != 0:
        bin_str += '0' * (8 - len(bin_str) % 8)
    return bytes(int(bin_str[i:i+8], 2) for i in range(0, len(bin_str), 8))

# ---------------- Embedding Function ----------------

def embed_video(video_file: str, message: str, password: str, output_file="stego_video.avi"):
    if not os.path.exists(video_file):
        raise FileNotFoundError(f"Cannot find video file: {video_file}")

    cap = cv2.VideoCapture(video_file)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {video_file}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    if width == 0 or height == 0 or frame_count == 0:
        cap.release()
        raise ValueError("Video has invalid dimensions or no frames!")

    if fps == 0:
        cap.release()
        raise ValueError("Video FPS is zero or invalid!")

    # Compress and encrypt message
    compressed_msg = zlib.compress(message.encode())
    salt, nonce, ciphertext = encrypt_message(compressed_msg, password)
    full_data = salt + nonce + ciphertext
    msg_len = len(full_data)

    # 4-byte header for payload length
    header = msg_len.to_bytes(4, 'big')
    full_bytes = header + full_data
    data_bin = bytes_to_bin_str(full_bytes)

    max_bits = frame_count * width * height * 3  # 3 channels per pixel
    if len(data_bin) > max_bits:
        cap.release()
        raise ValueError(
            f"Video too short! Max bits: {max_bits}, needed: {len(data_bin)}"
        )

    # Read frames
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()

    # Flatten all frames
    all_pixels = np.concatenate([frame.flatten() for frame in frames]).astype(np.uint8)

    # Embed LSB
    for i, bit in enumerate(data_bin):
        all_pixels[i] = (all_pixels[i] & 0b11111110) | int(bit)

    # Write new video (lossless codec FFV1)
    fourcc = cv2.VideoWriter_fourcc(*'FFV1')
    out = cv2.VideoWriter(output_file, fourcc, fps, (width, height))

    start = 0
    for frame in frames:
        n_pixels = frame.size
        new_frame_flat = all_pixels[start:start + n_pixels]
        new_frame = new_frame_flat.reshape(frame.shape)
        out.write(new_frame)
        start += n_pixels
    out.release()
    print(f"Message embedded in {output_file}")

# ---------------- Extraction Function ----------------

def extract_video(stego_file: str, password: str) -> str:
    if not os.path.exists(stego_file):
        raise FileNotFoundError(f"Cannot find video file: {stego_file}")

    cap = cv2.VideoCapture(stego_file)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video file: {stego_file}")

    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()

    all_pixels = np.concatenate([frame.flatten() for frame in frames]).astype(np.uint8)

    # Extract header (first 4 bytes = 32 bits)
    header_bits = [str(all_pixels[i] & 1) for i in range(32)]
    header_bytes = bytes(int(''.join(header_bits[i:i + 8]), 2) for i in range(0, 32, 8))
    msg_len = int.from_bytes(header_bytes, 'big')

    # Extract payload
    payload_bits = [str(all_pixels[32 + i] & 1) for i in range(msg_len * 8)]
    payload_bytes = bytes(int(''.join(payload_bits[i:i + 8]), 2) for i in range(0, len(payload_bits), 8))

    # Split salt, nonce, ciphertext
    salt = payload_bytes[:16]
    nonce = payload_bytes[16:28]
    ciphertext = payload_bytes[28:]

    # Decrypt (returns compressed bytes), then decompress
    compressed_msg = decrypt_message(salt, nonce, ciphertext, password)
    message = zlib.decompress(compressed_msg).decode()

    return message

# ---------------- Main ----------------

if __name__ == "__main__":
    cover_video = "data/sample_cover.avi"
    secret_msg = "This is a secret video message!"
    pwd = "StrongPassword123"

    embed_video(cover_video, secret_msg, pwd, "data/stego_video.avi")
    extracted_msg = extract_video("data/stego_video.avi", pwd)
    print("Extracted message:", extracted_msg)
