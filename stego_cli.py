import argparse
from stego.video_stego import embed_video, extract_video

def main():
    parser = argparse.ArgumentParser(description="Video Steganography CLI")
    subparsers = parser.add_subparsers(dest="command")

    embed_parser = subparsers.add_parser("embed")
    embed_parser.add_argument("-i", "--input", required=True)
    embed_parser.add_argument("-o", "--output", required=True)
    embed_parser.add_argument("-m", "--message", required=True)
    embed_parser.add_argument("-p", "--password", required=True)

    extract_parser = subparsers.add_parser("extract")
    extract_parser.add_argument("-i", "--input", required=True)
    extract_parser.add_argument("-p", "--password", required=True)

    args = parser.parse_args()

    if args.command == "embed":
        embed_video(args.input, args.message, args.password, args.output)
    elif args.command == "extract":
        message = extract_video(args.input, args.password)
        print("Extracted message:", message)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
