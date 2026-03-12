import os
import time
from config import INPUT_DIR, BG_MUSIC_DIR
from script_generator import generate_shorts_script
from asset_generator import generate_tts, generate_images
from video_editor import create_video

from utils import setup_resources

def main():
    print("YouTube Shorts Automation Started...")
    
    # 0. 리소스 설정 (폰트 등 자동 다운로드)
    setup_resources()
    
    # Ensure background music exists
    bg_music_path = os.path.join(BG_MUSIC_DIR, "background.mp3")
    
    while True:
        # Look for text files in the input folder
        files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.txt')]
        
        if not files:
            print("Waiting for new text files...")
            time.sleep(10)
            continue
        
        for file in files:
            try:
                file_path = os.path.join(INPUT_DIR, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    topic = f.read().strip()
                
                print(f"Processing topic: {topic}")
                
                # 1. Script Generation
                script = generate_shorts_script(topic)
                
                # 2. Asset Generation
                tts_file = generate_tts(script)
                image_files = generate_images(topic)
                
                # 3. Video Creation
                output_name = f"{os.path.splitext(file)[0]}.mp4"
                video_path = create_video(image_files, tts_file, script, output_name, bg_music_path)
                
                print(f"Successfully created video: {video_path}")
                
                # Move original file to a 'done' folder or delete
                done_dir = os.path.join(INPUT_DIR, "done")
                os.makedirs(done_dir, exist_ok=True)
                os.rename(file_path, os.path.join(done_dir, file))
                
            except Exception as e:
                print(f"Error processing {file}: {e}")
                
        time.sleep(5)

if __name__ == "__main__":
    main()
