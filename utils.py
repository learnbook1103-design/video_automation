import os
import requests
import zipfile
from config import FONT_DIR, FONT_PATH

def setup_resources():
    """
    필요한 리소스(폰트 등)가 없을 경우 자동으로 다운로드합니다.
    """
    # 1. 나눔스퀘어 폰트 확인 및 다운로드
    if not os.path.exists(FONT_PATH):
        print("나눔스퀘어 폰트를 다운로드합니다...")
        os.makedirs(FONT_DIR, exist_ok=True)
        # 나눔고딕 폰트 다운로드 (더 안정적인 구글 폰트 정적 링크 활용)
        font_url = "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Bold.ttf"
        try:
            response = requests.get(font_url, timeout=30)
            if response.status_code == 200:
                with open(FONT_PATH, "wb") as f:
                    f.write(response.content)
                print(f"폰트 다운로드 완료: {FONT_PATH}")
            else:
                print(f"폰트 다운로드 실패 (HTTP {response.status_code})")
        except Exception as e:
            print(f"폰트 다운로드 중 오류 발생: {e}")

    # 2. 배경음악 체크
    # (배경음악은 저작권 문제로 자동 다운로드가 조심스러우나, 
    # 최소한 폴더가 비어있을 때 경고를 주거나 기본 음악을 안내합니다.)
    pass

if __name__ == "__main__":
    setup_resources()
