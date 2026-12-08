import subprocess
import os
import sys

def video_to_audio(video_file, output_audio=None):
    """
    Video file ko audio file mein convert karta hai using ffmpeg
    
    Args:
        video_file: Input video file ka path
        output_audio: Output audio file ka naam (optional)
    """
    
    # Check karo ki video file exist karti hai
    if not os.path.exists(video_file):
        print(f"Error: Video file '{video_file}' nahi mili!")
        return False
    
    # Agar output filename nahi di gayi, to audio/ folder mein video ke naam se banao
    if output_audio is None:
        project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        audio_dir = os.path.join(project_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(video_file))[0]
        output_audio = os.path.join(audio_dir, f"{base_name}.mp3")
    
    try:
        print(f"Converting '{video_file}' to '{output_audio}'...")
        
        # ffmpeg command
        command = [
            'ffmpeg',
            '-i', video_file,           # Input video file
            '-vn',                       # Video stream ko ignore karo
            '-acodec', 'libmp3lame',    # MP3 codec use karo
            '-ab', '192k',              # Audio bitrate 192kbps
            '-ar', '44100',             # Sample rate 44.1kHz
            '-y',                        # Overwrite output file agar exist kare
            output_audio
        ]
        
        # ffmpeg command run karo
        subprocess.run(command, check=True)
        
        print(f"✓ Successfully converted! Audio saved: {output_audio}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Error: Conversion failed - {e}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    # Command line se use karne ke liye
    if len(sys.argv) < 2:
        print("Usage: python video_to_audio.py <video_file> [output_audio]")
        print("Example: python video_to_audio.py jjh.mp4")
        print("Example: python video_to_audio.py jjh.mp4 my_audio.mp3")
    else:
        video_file = sys.argv[1]
        output_audio = sys.argv[2] if len(sys.argv) > 2 else None
        video_to_audio(video_file, output_audio)
