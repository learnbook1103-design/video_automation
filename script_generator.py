from google import genai
from config import GEMINI_API_KEY

def generate_shorts_script(topic_text):
    """
    Google Gemini 1.5 Flash를 사용하여 대본과 이미지 프롬프트를 함께 생성합니다.
    """
    if not GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY가 .env 파일에 설정되지 않았습니다.")
        
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
    주제: {topic_text}
    
    위 주제를 바탕으로 유튜브 쇼츠 대본과 각 장면에 어울리는 이미지 프롬프트를 생성해줘.
    
    [출력 형식]
    1. 대본: (한국어 대본 내용, 줄바꿈으로 구분)
    ---
    2. 프롬프트: (장면별 이미지 생성을 위한 영어 프롬프트 5개, 줄바꿈으로 구분)
    
    [대본 가이드라인]
    - 30초 내외, 정보성, 한국어, 간결한 문장.
    
    [프롬프트 가이드라인]
    - 대본의 흐름에 따라 5개의 이미지가 필요함.
    - 각 프롬프트는 영어로 작성하며, 구체적인 묘사(cinematic, high quality 등)를 포함할 것.
    - 예: "A futuristic city under a neon sky, cinematic lighting, ultra-detailed"
    """
    
    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=prompt
    )
    
    content = response.text.strip()
    
    # 파싱 로직
    parts = content.split('---')
    script_part = parts[0].replace('1. 대본:', '').strip()
    prompt_part = parts[1].replace('2. 프롬프트:', '').strip() if len(parts) > 1 else ""
    
    script_segments = [s.strip() for s in script_part.split('\n') if s.strip()]
    image_prompts = [p.strip() for p in prompt_part.split('\n') if p.strip()]
    
    # 프롬프트가 모자라거나 파싱 실패 시 기본값 생성
    if not image_prompts:
        image_prompts = [f"Cinematic illustration of {topic_text} video scene {i+1}" for i in range(5)]
        
    return {
        "script": script_segments,
        "prompts": image_prompts[:5] # 최대 5개 유지
    }

def extract_scenes_from_storyboard(raw_text):
    """
    사용자가 입력한 원고를 기반으로 장면별 자막과 프롬프트를 추출합니다.
    """
    if not GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY가 설정되지 않았습니다.")
        
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
    원고 내용: {raw_text}
    
    위 원고를 바탕으로 유튜브 쇼츠 제작을 위한 장면(Scene)을 분할해줘.
    
    [요구사항]
    1. 각 장면은 '자막(한국어)'과 그에 어울리는 '이미지 프롬프트(영어)'로 구성될 것.
    2. 장면은 총 5~8개 사이로 적절히 나누어줘.
    3. 출력 형식은 반드시 아래의 JSON 형식을 지켜줘:
       [
         {{"text": "자막 내용1", "prompt": "Image prompt in English 1"}},
         {{"text": "자막 내용2", "prompt": "Image prompt in English 2"}}
       ]
    4. 텍스트만 출력하고 다른 설명은 하지 마.
    """
    
    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=prompt
    )
    
    import json
    import re
    
    content = response.text.strip()
    # JSON 부분만 추출 (가끔 AI가 ```json ... ``` 을 포함하므로)
    match = re.search(r'\[.*\]', content, re.DOTALL)
    if match:
        json_str = match.group(0)
        try:
            return json.loads(json_str)
        except:
            pass
            
    # 파싱 실패 시 기본 구조 반환
    return [{"text": line.strip(), "prompt": f"Cinematic scene for: {line.strip()}"} 
            for line in raw_text.split('\n') if line.strip()][:5]
