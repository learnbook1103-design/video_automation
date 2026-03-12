import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

def fix_and_download():
    client = genai.Client(api_key=api_key)
    
    # 아까 생성된 비디오가 있다면 operation을 다시 가져올 수 있을 텐데, 
    # 새로 생성하는 게 확실할 것 같습니다. (테스트용이므로)
    prompt = "A cinematic close-up of a futuristic robot eye"
    model_id = "veo-3.1-fast-generate-preview"

    print("🎬 Veo 비디오 생성 및 다운로드 재시도...")
    
    try:
        operation = client.models.generate_videos(
            model=model_id,
            prompt=prompt,
        )

        while not operation.done:
            print("⌛ 대기 중...")
            time.sleep(15)
            operation = client.operations.get(operation)

        if operation.response and operation.response.generated_videos:
            video = operation.response.generated_videos[0]
            output_file = "veo_result_fixed.mp4"
            
            print(f"✅ 생성 성공. 다운로드 시도 중...")
            
            # SDK 문서를 참고한 다운로드 방식 (기본적으로 file 인자만 필요할 수 있음)
            # 또는 비디오 객체 자체가 이미지/비디오 바이트를 가지고 있는지 확인
            try:
                # 1. SDK의 새로운 방식 시도
                file_data = client.files.download(file=video.video)
                with open(output_file, "wb") as f:
                    f.write(file_data)
                print(f"🚀 파일 저장 완료: {output_file}")
            except Exception as e1:
                print(f"⚠️ 방식 1 실패: {e1}")
                try:
                    # 2. 다른 인자명 시도 (sdk 버전에 따라 'dest' 일 수 있음)
                    client.files.download(file=video.video, dest=output_file)
                    print(f"🚀 파일 저장 완료 (dest 방식): {output_file}")
                except Exception as e2:
                    print(f"⚠️ 방식 2 실패: {e2}")
                    # 3. 마지막 수단: 객체 내 데이터 직접 접근
                    if hasattr(video.video, 'video_bytes'):
                         with open(output_file, "wb") as f:
                             f.write(video.video.video_bytes)
                         print(f"🚀 파일 저장 완료 (video_bytes): {output_file}")
        else:
             print("❌ 결과물이 없습니다.")

    except Exception as e:
        print(f"❌ 최종 실패: {e}")

if __name__ == "__main__":
    fix_and_download()
