import numpy as np
import soundfile as sf
from stego.encryption import encrypt_message, decrypt_message

def embed_audio(audio_file: str, message:str, password: str, output_file="stego_audio.wav"):

    #encrypt mess
    salt, nonce, ciphertxt = encrypt_message(message, password)
    data = salt+nonce+ciphertxt
    bin_data = ''.join(format(byte,'08b') for byte in data)
    bin_data += '1111111111111110'  # delimiter

    data, samplerate = sf.read(audio_file, dtype='int16')
    flatdata = data.flatten()

    # #convert float samples [-1,1] to int16 for LSB
    # data_int = np.int16(flatdata* 32767)

    if len(bin_data) > len(flatdata):
        raise ValueError("Audio too short!")

    for i, bit in enumerate(bin_data):
        flatdata[i] = (flatdata[i] & ~1) | int(bit) 

    #convert back
    # stego_data = data_int.astype(np.float32) / 32767
    # stego_data = stego_data.reshape(data.shape)

    sf.write(output_file, flatdata.reshape(data.shape), samplerate, subtype='PCM_16')
    print(f"Message embedded in{output_file}")

def extract_audio(stego_file: str, password:str):
    
    data, samplerate = sf.read(stego_file, dtype='int16')
    flatdata = data.flatten()

    # data_int = np.int16(flatdata * 32767)

    data_bin = ""
    for sample in flatdata:
        data_bin += str(sample & 1)

    del_idx = data_bin.find('1111111111111110')
    if del_idx == -1:
        raise ValueError("Delimeter not found")
    
    data_bin = data_bin[:del_idx]

    all_bytes = [data_bin[i:i+8] for i in range(0, len(data_bin), 8)]
    final_bytes = bytes(int(byt, 2) for byt in all_bytes)

    salt = final_bytes[:16]
    nonce = final_bytes[16:28]
    ciphertext = final_bytes[28:]
    
    return decrypt_message(salt, nonce, ciphertext, password)

if __name__ == "__main__":
    cover_audio = "data/sample_cover.wav"
    secret_msg = "This is a secret audio message!"
    pwd = "StrongPassword123"
    
    embed_audio(cover_audio, secret_msg, pwd, "data/stego_audio.wav")
    
    extracted_msg = extract_audio("data/stego_audio.wav", pwd)
    print("Extracted message:", extracted_msg)
