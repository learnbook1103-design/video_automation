import os
import asyncio
import requests
import edge_tts
import random
import time
import config
from config import TTS_PATH, IMAGE_DIR
from google import genai

async def generate_tts_async(text_segments):
    """
    Edge-TTS를 사용하여 무료로 고퀄리티 한국어 음성을 생성합니다.
    """
    full_text = " ".join(text_segments)
    # 선희(SunHi) 목소리는 자연스러운 한국어 여성 음성입니다.
    voice = "ko-KR-SunHiNeural"
    
    communicate = edge_tts.Communicate(full_text, voice)
    await communicate.save(TTS_PATH)
    return TTS_PATH

def generate_tts(text_segments):
    """
    동기 루프에서 비동기 TTS 생성을 호출합니다.
    """
    return asyncio.run(generate_tts_async(text_segments))


def generate_images(prompts):
    """
    이미지 프롬프트 리스트를 받아 이미지를 생성하고 파일 경로 리스트를 반환합니다.
    """
    image_paths = []
    num_images = len(prompts)
    
    # 설정에 따라 엔진 선택
    engine = getattr(config, 'IMAGE_GENERATOR', 'pollinations')
    
    if engine == 'google' and getattr(config, 'GEMINI_API_KEY', None):
        print("🚀 Using Google Gemini 2.0 Native for image generation...")
        try:
            client = genai.Client(api_key=config.GEMINI_API_KEY)
            for i, prompt_text in enumerate(prompts):
                print(f"구글 네이티브 이미지 {i+1}/{num_images} 생성 중...")
                try:
                    # '나노 바나나' 테스트에서 성공한 방식 적용
                    response = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=[f"Create a high-quality 9:16 vertical cinematic image for this scene: {prompt_text}"]
                    )
                    
                    found = False
                    for part in response.parts:
                        if part.inline_data:
                            image_name = f"image_{i}.png"
                            image_path = os.path.join(IMAGE_DIR, image_name)
                            with open(image_path, "wb") as f:
                                f.write(part.inline_data.data)
                            image_paths.append(image_path)
                            found = True
                            break
                    
                    if not found:
                        raise Exception("No image data found in Google response")
                        
                except Exception as e:
                    print(f"⚠️ Google Native failed for scene {i}, falling back to Pollinations: {e}")
                    image_paths.append(generate_pollinations_image(prompt_text, i))
        except Exception as e:
            print(f"❌ Google SDK Error: {e}. Falling back to Pollinations for all.")
            for i, p in enumerate(prompts):
                image_paths.append(generate_pollinations_image(p, i))
    else:
        # 기본값: Pollinations AI
        for i, prompt_text in enumerate(prompts):
            image_paths.append(generate_pollinations_image(prompt_text, i))
            
    return image_paths

def generate_pollinations_image(prompt_text, index):
    """Pollinations AI를 사용하여 이미지를 생성합니다."""
    print(f"무료 이미지 {index+1} 생성 중...")
    full_prompt = f"{prompt_text}, vertical 9:16 aspect ratio, high resolution, cinematic style"
    encoded_prompt = requests.utils.quote(full_prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1792&seed={random.randint(0, 1000000)}&nologo=true"
    
    # 최대 3회 재시도
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                image_name = f"image_{index}.png"
                image_path = os.path.join(IMAGE_DIR, image_name)
                with open(image_path, 'wb') as f:
                    f.write(response.content)
                return image_path
            elif response.status_code == 429:
                time.sleep(5)
        except Exception as e:
            print(f"Pollinations retry {attempt+1}: {e}")
            time.sleep(2)
    return None
