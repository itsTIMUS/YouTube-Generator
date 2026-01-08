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
        'nocheckcertificate': True,
        # --- THE FIX: PRETEND TO BE ANDROID ---
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'web']
            }
        }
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
