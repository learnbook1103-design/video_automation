import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "inputs")
ASSET_DIR = os.path.join(BASE_DIR, "assets")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
BG_MUSIC_DIR = os.path.join(BASE_DIR, "background_music")
FONT_DIR = os.path.join(BASE_DIR, "fonts")

# Sub-asset paths
TTS_PATH = os.path.join(ASSET_DIR, "tts.mp3")
IMAGE_DIR = os.path.join(ASSET_DIR, "images")

# Ensure IMAGE_DIR exists
os.makedirs(IMAGE_DIR, exist_ok=True)

# Formatting Constants
SUBTITLE_BG_COLOR = None  # Transparent# Subtitle settings
SUBTITLE_FONT_SIZE = 50

# Image generation settings
# 'pollinations' (Free, Backup) or 'google' (Official Native Gemini 2.0 Image)
IMAGE_GENERATOR = 'google'
SUBTITLE_COLOR = "white"
SUBTITLE_STROKE_COLOR = "black"
SUBTITLE_STROKE_WIDTH = 2
SUBTITLE_Y_POSITION = 1400  # Positioned at the lower part for 1080x1920
# We'll need the actual path to the font file
FONT_PATH = os.path.join(FONT_DIR, "NanumGothic-Bold.ttf")
