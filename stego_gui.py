import streamlit as st
from stego.video_stego import embed_video, extract_video
from stego.image_stego import embed_LSB, extract_LSB
from stego.audio_stego import embed_audio, extract_audio
import os

st.set_page_config(page_title="Secure Steganography Suite", layout="centered")
st.title("🔒 Secure Steganography Suite")
st.write("Embed and extract secret messages in video, image, and audio files.")

# ---------------- Tabs ----------------
tab1, tab2 = st.tabs(["Embed Message", "Extract Message"])

# ---------------- Embed Tab ----------------
with tab1:
    st.header("Embed Secret Message")
    
    file_type_embed = st.selectbox("Select File Type", ["Video", "Image", "Audio"], key="embed_type")
    input_file_embed = st.file_uploader("Upload Input File", type={
        "Video": ["mp4", "avi", "mkv"],
        "Image": ["png", "bmp"],
        "Audio": ["wav"]
    }[file_type_embed], key="embed_input")

    password_embed = st.text_input("Enter Password", type="password", key="embed_pw")
    message_embed = st.text_area("Enter Secret Message", key="embed_msg")

    output_file_name_embed = ""
    if input_file_embed:
        name, ext = os.path.splitext(input_file_embed.name)
        out_ext = {"Video": ".avi", "Image": ".png", "Audio": ".wav"}[file_type_embed]
        output_file_name_embed = st.text_input("Output File Name", value=f"{name}_stego{out_ext}", key="embed_output")

    if st.button("Embed"):
        if not input_file_embed or not password_embed or not message_embed or not output_file_name_embed:
            st.error("Please provide all required fields!")
        else:
            try:
                st.info("Embedding in progress...")

                # Save uploaded file temporarily
                temp_input_path = f"temp_{input_file_embed.name}"
                with open(temp_input_path, "wb") as f:
                    f.write(input_file_embed.getbuffer())

                output_path = output_file_name_embed
                if file_type_embed == "Video":
                    embed_video(temp_input_path, message_embed, password_embed, output_path)
                elif file_type_embed == "Image":
                    embed_LSB(temp_input_path, message_embed, password_embed, output_path)
                elif file_type_embed == "Audio":
                    embed_audio(temp_input_path, message_embed, password_embed, output_path)

                st.success(f"Message embedded successfully into {output_path}")
                st.download_button("Download Embedded File", data=open(output_path, "rb"), file_name=os.path.basename(output_path))

            except Exception as e:
                st.error(f"Error: {e}")
# ---------------- Extract Tab ----------------
with tab2:
    st.header("Extract Secret Message")
    
    file_type_extract = st.selectbox("Select File Type", ["Video", "Image", "Audio"], key="extract_type")
    input_file_extract = st.file_uploader("Upload Stego File", type={
        "Video": ["mp4", "avi", "mkv"],
        "Image": ["png", "bmp"],
        "Audio": ["wav"]
    }[file_type_extract], key="extract_input")

    password_extract = st.text_input("Enter Password", type="password", key="extract_pw")

    if st.button("Extract"):
        if not input_file_extract or not password_extract:
            st.error("Please provide all required fields!")
        else:
            try:
                st.info("Extracting message...")

                # Save uploaded file temporarily
                temp_input_path = f"temp_{input_file_extract.name}"
                with open(temp_input_path, "wb") as f:
                    f.write(input_file_extract.getbuffer())

                # Extract message (all return bytes)
                if file_type_extract == "Video":
                    extracted_msg = extract_video(temp_input_path, password_extract)
                elif file_type_extract == "Image":
                    extracted_msg = extract_LSB(temp_input_path, password_extract)
                elif file_type_extract == "Audio":
                    extracted_msg = extract_audio(temp_input_path, password_extract)

                # Decode bytes to string
                try:
                    extracted_msg_str = extracted_msg.decode("utf-8")
                except AttributeError:
                    # Already a string
                    extracted_msg_str = extracted_msg
                except UnicodeDecodeError:
                    # Fallback if not utf-8
                    extracted_msg_str = str(extracted_msg)

                st.success("Message extracted successfully!")
                st.text_area("Extracted Message", extracted_msg_str, height=200)

            except Exception as e:
                st.error(f"Error: {e}")


# ---------------- Optional Previews ----------------
if "Image" in [file_type_embed, file_type_extract]:
    uploaded_image = input_file_embed if "embed" in st.session_state else input_file_extract
    if uploaded_image and uploaded_image.type.startswith("image"):
        st.image(uploaded_image, caption="Preview", use_column_width=True)
