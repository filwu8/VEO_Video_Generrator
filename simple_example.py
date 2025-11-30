"""
Veo 3.1 视频生成 - 简单示例
无需前端，直接运行即可生成视频
"""
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 加载环境变量
load_dotenv()


def generate_video(
    prompt: str,
    output_filename: str = "output.mp4",
    negative_prompt: str = "",
    aspect_ratio: str = "16:9",
    resolution: str = "720p"
):
    """
    使用 Veo 3.1 生成视频
    
    Args:
        prompt: 视频描述提示词
        output_filename: 输出文件名
        negative_prompt: 负面提示词（不想出现的内容）
        aspect_ratio: 画面比例 ("16:9", "9:16", "1:1")
        resolution: 分辨率 ("720p", "1080p")
    """
    # 初始化客户端
    client = genai.Client()
    
    # 配置生成参数
    config = types.GenerateVideosConfig(
        aspect_ratio=aspect_ratio,
        resolution=resolution,
    )
    if negative_prompt:
        config.negative_prompt = negative_prompt
    
    print(f"🎬 开始生成视频...")
    print(f"   提示词: {prompt}")
    print(f"   比例: {aspect_ratio}, 分辨率: {resolution}")
    
    # 启动生成任务
    operation = client.models.generate_videos(
        model="veo-3.1-fast-generate-preview",
        prompt=prompt,
        config=config,
    )
    
    # 等待生成完成
    print("⏳ 等待视频生成中...")
    while not operation.done:
        time.sleep(20)
        operation = client.operations.get(operation)
        print("   仍在处理...")
    
    # 下载并保存视频
    print("📥 下载视频...")
    generated_video = operation.response.generated_videos[0]
    client.files.download(file=generated_video.video)
    generated_video.video.save(output_filename)
    
    print(f"✅ 视频已保存: {output_filename}")
    return output_filename


if __name__ == "__main__":
    # 示例：生成一个金毛犬在向日葵田里玩耍的视频
    generate_video(
        prompt="a close-up shot of a golden retriever playing in a field of sunflowers, cinematic lighting, slow motion",
        output_filename="golden_retriever.mp4",
        negative_prompt="barking, woofing, blurry",
        aspect_ratio="9:16",
        resolution="720p"
    )
