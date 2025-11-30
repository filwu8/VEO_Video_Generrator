"""
Veo 3.1 视频生成器 - Flask 后端
"""
import os
import time
import uuid
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_file, send_from_directory
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 加载环境变量（override=True 强制覆盖系统环境变量）
load_dotenv(override=True)

app = Flask(__name__, static_folder='static')

# 存储生成任务状态
tasks = {}

# 历史记录文件
HISTORY_FILE = "generation_history.json"


def load_history():
    """加载历史记录"""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def save_history(history):
    """保存历史记录"""
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# 视频保存目录
VIDEO_DIR = "generated_videos"
os.makedirs(VIDEO_DIR, exist_ok=True)

# 初始化 Google GenAI 客户端
client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/api/generate', methods=['POST'])
def generate_video():
    """启动视频生成任务"""
    data = request.json
    prompt = data.get('prompt', '')
    negative_prompt = data.get('negative_prompt', '')
    aspect_ratio = data.get('aspect_ratio', '16:9')
    resolution = data.get('resolution', '720p')
    
    if not prompt:
        return jsonify({'error': '请输入提示词'}), 400
    
    task_id = str(uuid.uuid4())
    
    try:
        # 配置视频生成参数
        config = types.GenerateVideosConfig(
            aspect_ratio=aspect_ratio,
            resolution=resolution,
        )
        if negative_prompt:
            config.negative_prompt = negative_prompt
        
        # 启动生成
        operation = client.models.generate_videos(
            model="veo-3.1-fast-generate-preview",
            prompt=prompt,
            config=config,
        )
        
        tasks[task_id] = {
            'status': 'processing',
            'operation': operation,
            'prompt': prompt,
            'negative_prompt': negative_prompt,
            'aspect_ratio': aspect_ratio,
            'resolution': resolution,
            'video_path': None,
            'error': None,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({'task_id': task_id, 'status': 'processing'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<task_id>')
def check_status(task_id):
    """检查任务状态"""
    if task_id not in tasks:
        return jsonify({'error': '任务不存在'}), 404
    
    task = tasks[task_id]
    
    if task['status'] == 'completed':
        return jsonify({
            'status': 'completed',
            'video_url': f'/api/video/{task_id}'
        })
    
    if task['status'] == 'error':
        return jsonify({'status': 'error', 'error': task['error']})
    
    # 检查操作状态
    try:
        operation = client.operations.get(task['operation'])
        task['operation'] = operation
        
        if operation.done:
            # 下载并保存视频
            generated_video = operation.response.generated_videos[0]
            client.files.download(file=generated_video.video)
            
            video_filename = f"{task_id}.mp4"
            video_path = os.path.join(VIDEO_DIR, video_filename)
            generated_video.video.save(video_path)
            
            task['status'] = 'completed'
            task['video_path'] = video_path
            
            # 保存到历史记录
            history = load_history()
            history.insert(0, {
                'task_id': task_id,
                'prompt': task['prompt'],
                'negative_prompt': task.get('negative_prompt', ''),
                'aspect_ratio': task.get('aspect_ratio', '16:9'),
                'resolution': task.get('resolution', '720p'),
                'created_at': task.get('created_at', datetime.now().isoformat()),
                'video_path': video_path
            })
            save_history(history)
            
            return jsonify({
                'status': 'completed',
                'video_url': f'/api/video/{task_id}'
            })
        
        return jsonify({'status': 'processing'})
    
    except Exception as e:
        task['status'] = 'error'
        task['error'] = str(e)
        return jsonify({'status': 'error', 'error': str(e)})


@app.route('/api/video/<task_id>')
def get_video(task_id):
    """获取生成的视频"""
    # 先检查内存中的任务
    if task_id in tasks:
        task = tasks[task_id]
        if task['status'] != 'completed' or not task['video_path']:
            return jsonify({'error': '视频未就绪'}), 400
        return send_file(task['video_path'], mimetype='video/mp4')
    
    # 从历史记录中查找
    history = load_history()
    for item in history:
        if item['task_id'] == task_id:
            if os.path.exists(item['video_path']):
                return send_file(item['video_path'], mimetype='video/mp4')
            return jsonify({'error': '视频文件不存在'}), 404
    
    return jsonify({'error': '任务不存在'}), 404


@app.route('/api/history')
def get_history():
    """获取生成历史"""
    history = load_history()
    return jsonify(history)


@app.route('/api/history/<task_id>')
def get_history_item(task_id):
    """获取单个历史记录"""
    history = load_history()
    for item in history:
        if item['task_id'] == task_id:
            return jsonify(item)
    return jsonify({'error': '记录不存在'}), 404


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, port=port)
