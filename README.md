# Veo 3.1 视频生成器

使用 Google Veo 3.1 API 生成 AI 视频的工具。

## 安装

```bash
pip install -r requirements.txt
```

## 配置

1. 复制环境变量模板：
```bash
copy .env.example .env
```

2. 编辑 `.env` 文件，填入你的 API Key：
```
GOOGLE_API_KEY=your_api_key_here
```

## 使用方式

### 1. 简单脚本（无前端）

```bash
python simple_example.py
```

### 2. Web 界面

```bash
python app.py
```

然后访问 http://localhost:5000

## 参数说明

| 参数 | 说明 | 可选值 |
|------|------|--------|
| prompt | 视频描述 | 任意文本 |
| negative_prompt | 不想出现的内容 | 任意文本 |
| aspect_ratio | 画面比例 | 16:9, 9:16, 1:1 |
| resolution | 分辨率 | 720p, 1080p |
