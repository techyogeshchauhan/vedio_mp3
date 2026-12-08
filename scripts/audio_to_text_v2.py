import speech_recognition as sr
from pydub import AudioSegment
from pydub.silence import split_on_silence
import os
import sys

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Audio file path (usage: python scripts/audio_to_text_v2.py <audio_file>)
audio_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(project_dir, "audio", "vedio.mp3")

# Output goes to transcripts/, named after the audio file, so older transcripts are not overwritten
audio_name = os.path.splitext(os.path.basename(audio_path))[0]
output_path = os.path.join(project_dir, "transcripts", f"{audio_name}_transcription.txt")

print("Loading audio file...")
audio = AudioSegment.from_mp3(audio_path)

# Split audio into chunks based on silence
print("Splitting audio into chunks...")
chunks = split_on_silence(
    audio,
    min_silence_len=500,  # minimum silence length in ms
    silence_thresh=audio.dBFS - 14,
    keep_silence=500
)

print(f"Found {len(chunks)} chunks")

# Initialize recognizer
recognizer = sr.Recognizer()

# Process each chunk
full_text = []
for i, chunk in enumerate(chunks):
    print(f"Processing chunk {i+1}/{len(chunks)}...")
    
    # Export chunk to temporary WAV file
    chunk_path = f"temp_chunk_{i}.wav"
    chunk.export(chunk_path, format="wav")
    
    # Recognize speech
    with sr.AudioFile(chunk_path) as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data, language="hi-IN")  # Change to "en-US" for English
            full_text.append(text)
            print(f"  Chunk {i+1}: {text[:50]}...")
        except sr.UnknownValueError:
            print(f"  Chunk {i+1}: Could not understand")
        except sr.RequestError as e:
            print(f"  Chunk {i+1}: Error - {e}")
    
    # Clean up temporary file
    os.remove(chunk_path)

# Combine all text
final_text = " ".join(full_text)

print("\n--- Transcribed Text ---")
print(final_text)

# Save to file
with open(output_path, "w", encoding="utf-8") as f:
    f.write(final_text)

print(f"\nText saved to {output_path}")
print("Conversion completed!")
