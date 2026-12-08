"""
Audio (ya video) file ko text mein convert karta hai using Whisper.
Sab kuch isi computer par chalta hai, audio kahin upload nahi hota.

Usage:
    python scripts/audio_to_text_whisper.py audio/vedio.mp3
    python scripts/audio_to_text_whisper.py audio/vedio.mp3 --language en
    python scripts/audio_to_text_whisper.py audio/vedio.mp3 --model large-v3
"""
import argparse
import os
import sys
import time

from faster_whisper import WhisperModel

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRANSCRIPTS_DIR = os.path.join(PROJECT_DIR, "transcripts")


def timestamp(seconds):
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def main():
    parser = argparse.ArgumentParser(description="Audio to text using Whisper")
    parser.add_argument("audio_file")
    parser.add_argument("--model", default="large-v3-turbo")
    parser.add_argument("--language", default="hi", help="hi = Hindi, en = English")
    parser.add_argument("--output", help="default: transcripts/<audio name>_whisper.txt")
    args = parser.parse_args()

    # Windows console par Hindi text print karne ke liye
    sys.stdout.reconfigure(encoding="utf-8")

    if not os.path.exists(args.audio_file):
        sys.exit(f"Error: Audio file '{args.audio_file}' nahi mili!")

    output_path = args.output
    if output_path is None:
        name = os.path.splitext(os.path.basename(args.audio_file))[0]
        output_path = os.path.join(TRANSCRIPTS_DIR, f"{name}_whisper.txt")
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    print(f"Loading model '{args.model}' (first time par download hoga)...", flush=True)
    model = WhisperModel(
        args.model, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() // 2
    )

    print("Transcribing...", flush=True)
    start = time.time()
    segments, info = model.transcribe(
        args.audio_file,
        language=args.language,
        beam_size=5,
        vad_filter=True,                    # Silence skip karo
        condition_on_previous_text=False,   # Ek hi line baar-baar repeat hone se roko
    )

    # Pehle .partial file mein likho, taaki adhura run purani transcript ko kharab na kare
    partial_path = output_path + ".partial"
    with open(partial_path, "w", encoding="utf-8") as f:
        for segment in segments:
            line = f"[{timestamp(segment.start)}] {segment.text.strip()}"
            f.write(line + "\n")
            f.flush()
            print(f"{100 * segment.end / info.duration:3.0f}% {line}", flush=True)
    os.replace(partial_path, output_path)

    print(f"\nDone in {(time.time() - start) / 60:.1f} min. Text saved to {output_path}")


if __name__ == "__main__":
    main()
