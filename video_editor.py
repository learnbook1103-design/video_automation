import os
from moviepy import ImageClip, AudioFileClip, TextClip, CompositeVideoClip, concatenate_videoclips
from config import FONT_PATH, SUBTITLE_BG_COLOR, SUBTITLE_FONT_SIZE, SUBTITLE_COLOR, OUTPUT_DIR

def create_video(image_paths, tts_path, script_segments, output_filename, bg_music_path=None):
    """
    Assembles images, TTS, and script segments into a video with subtitles.
    """
    audio = AudioFileClip(tts_path)
    audio_duration = audio.duration
    
    # Calculate duration per image
    duration_per_image = audio_duration / len(image_paths)
    
    # Create image clips with consistent resolution (1080x1920)
    image_clips = []
    target_size = (1080, 1920)
    
    for img_path in image_paths:
        try:
            # Resize image to fit target resolution exactly
            clip = ImageClip(img_path).with_duration(duration_per_image).resized(target_size)
            image_clips.append(clip)
        except Exception as e:
            print(f"이미지 로드 오류 ({img_path}): {e}")
    
    if not image_clips:
        raise Exception("사용 가능한 이미지가 없습니다.")
        
    video = concatenate_videoclips(image_clips, method="compose")
    video = video.with_audio(audio)
    
    # Create subtitle clips
    subtitle_duration = audio_duration / len(script_segments)
    subtitle_clips = []
    
    for i, segment in enumerate(script_segments):
        # Use 80% of width for subtitles to give more space for wrapping
        txt_width = int(target_size[0] * 0.8) 
        
        try:
            from config import SUBTITLE_STROKE_COLOR, SUBTITLE_STROKE_WIDTH, SUBTITLE_Y_POSITION, SUBTITLE_FONT_SIZE
            # Adding a space at both ends to prevent edge clipping of characters
            display_text = f" {segment} "
            
            txt_clip = TextClip(
                text=display_text,
                font_size=SUBTITLE_FONT_SIZE,
                color=SUBTITLE_COLOR,
                bg_color=SUBTITLE_BG_COLOR,
                font=FONT_PATH,
                stroke_color=SUBTITLE_STROKE_COLOR,
                stroke_width=SUBTITLE_STROKE_WIDTH,
                method='caption',
                horizontal_align='center',
                size=(txt_width, None)
            ).with_start(i * subtitle_duration).with_duration(subtitle_duration)
            
            # Check for invalid sizes
            if txt_clip.w == 0 or txt_clip.h == 0:
                continue
                
            # Place perfectly at the center of X-axis and at the set Y position
            # Making sure the clip's anchor point doesn't cause offset
            txt_clip = txt_clip.with_position(('center', SUBTITLE_Y_POSITION))
            subtitle_clips.append(txt_clip)
        except Exception as e:
            print(f"자막 생성 오류 ('{segment[:10]}...'): {e}")
    
    # Final composite
    result = CompositeVideoClip([video] + subtitle_clips, size=target_size)
    
    # Add background music if provided
    if bg_music_path and os.path.exists(bg_music_path):
        try:
            bg_music = AudioFileClip(bg_music_path).multiply_volume(0.1).with_duration(audio_duration)
            # Mix background music with TTS
            from moviepy import CompositeAudioClip
            final_audio = CompositeAudioClip([audio, bg_music.with_start(0)])
            result = result.with_audio(final_audio)
        except Exception as e:
            print(f"배경음악 로드 실패 (음악 없이 진행): {e}")
    else:
        print("배경음악이 설정되지 않았거나 파일이 없어 음악 없이 제작합니다.")
    
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    result.write_videofile(output_path, fps=24, codec="libx264")
    
    return output_path
