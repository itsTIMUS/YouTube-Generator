import yt_dlp
import os

def download_audio(youtube_url, output_folder="temp_audio"):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '96', 
        }],
        'outtmpl': f'{output_folder}/%(id)s.%(ext)s',
        'quiet': True,
        'no_warnings': True,
        # --- NEW: ANTI-BLOCKING MEASURES ---
        'nocheckcertificate': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            video_id = info['id']
            video_title = info.get('title', 'Unknown Video')
            
            file_path = os.path.join(output_folder, f"{video_id}.mp3")
            
            return file_path, video_title
    except Exception as e:
        print(f"Error downloading: {e}")
        return None, None
