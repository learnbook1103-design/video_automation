from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import threading
import uuid
from script_generator import generate_shorts_script, extract_scenes_from_storyboard
from asset_generator import generate_tts, generate_images
from video_editor import create_video
from config import OUTPUT_DIR, BG_MUSIC_DIR
from utils import setup_resources

app = Flask(__name__)
CORS(app)

# Global dictionary to track job status
jobs = {}

def process_video_task(job_id, topic=None, scenes=None):
    try:
        if scenes:
            # Storyboard mode: use provided scenes
            script = [s['text'] for s in scenes]
            prompts = [s['prompt'] for s in scenes]
        else:
            # AI mode: generate script and prompts
            jobs[job_id]['status'] = 'generating_script'
            result = generate_shorts_script(topic)
            script = result['script']
            prompts = result['prompts']
        
        jobs[job_id]['status'] = 'generating_assets'
        tts_file = generate_tts(script)
        image_files = generate_images(prompts)
        
        jobs[job_id]['status'] = 'editing_video'
        bg_music_path = os.path.join(BG_MUSIC_DIR, "background.mp3")
        output_name = f"video_{job_id}.mp4"
        video_path = create_video(image_files, tts_file, script, output_name, bg_music_path)
        
        jobs[job_id]['status'] = 'completed'
        jobs[job_id]['output_url'] = f"/download/{output_name}"
        jobs[job_id]['video_path'] = video_path
    except Exception as e:
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    topic = data.get('topic', '').strip()
    if not topic:
        return jsonify({'error': '주제를 입력해주세요.'}), 400
    
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {'status': 'pending', 'topic': topic}
    
    thread = threading.Thread(target=process_video_task, args=(job_id, topic))
    thread.start()
    
    return jsonify({'job_id': job_id})

@app.route('/generate_storyboard', methods=['POST'])
def generate_storyboard():
    data = request.json
    scenes = data.get('scenes', [])
    if not scenes:
        return jsonify({'error': '장면 정보를 입력해주세요.'}), 400
    
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {'status': 'pending', 'mode': 'storyboard'}
    
    thread = threading.Thread(target=process_video_task, kwargs={'job_id': job_id, 'scenes': scenes})
    thread.start()
    
    return jsonify({'job_id': job_id})

@app.route('/parse_storyboard', methods=['POST'])
def parse_storyboard():
    data = request.json
    text = data.get('text', '').strip()
    if not text:
        return jsonify({'error': '분석할 원고를 입력해주세요.'}), 400
    
    try:
        scenes = extract_scenes_from_storyboard(text)
        return jsonify({'scenes': scenes})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/status/<job_id>')
def status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': '존재하지 않는 작업입니다.'}), 404
    return jsonify(job)

if __name__ == '__main__':
    setup_resources()
    app.run(host='0.0.0.0', port=5000, debug=True)
