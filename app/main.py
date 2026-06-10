# ==============================================================================
# douyin-down-api - V5.0
# 支持抖音4K无水印视频解析 + 外链播放
# Based on: https://github.com/Evil0ctal/Douyin_TikTok_Download_API
# ==============================================================================

import uvicorn
import os
import yaml
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import router as api_router

# Load Config
config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
with open(config_path, 'r', encoding='utf-8') as file:
    config = yaml.safe_load(file)

Host_IP = config['API']['Host_IP']
Host_Port = config['API']['Host_Port']

# API Tags
tags_metadata = [
    {
        "name": "Douyin-Enhanced-API",
        "description": "**(抖音增强API - 4K无水印解析/视频代理播放/状态监控)**",
    },
    {
        "name": "Hybrid-API",
        "description": "**(混合数据接口/Hybrid-API data endpoints)**",
    },
    {
        "name": "Douyin-Web-API",
        "description": "**(抖音Web数据接口/Douyin-Web-API data endpoints)**",
    },
    {
        "name": "TikTok-Web-API",
        "description": "**(TikTok-Web-API数据接口/TikTok-Web-API data endpoints)**",
    },
    {
        "name": "TikTok-App-API",
        "description": "**(TikTok-App-API数据接口/TikTok-App-API data endpoints)**",
    },
    {
        "name": "Bilibili-Web-API",
        "description": "**(Bilibili-Web-API数据接口/Bilibili-Web-API data endpoints)**",
    },
    {
        "name": "iOS-Shortcut",
        "description": "**(iOS快捷指令数据接口/iOS-Shortcut data endpoints)**",
    },
    {
        "name": "Download",
        "description": "**(下载数据接口/Download data endpoints)**",
    },
]

version = "V5.0.0"
update_time = "2025/06/10"
environment = config.get('API', {}).get('Environment', 'Demo')

description = f"""
### douyin-down-api

#### 功能
- **4K无水印解析**: 自动识别最高画质，提取无水印直链
- **外链播放**: 通过代理端点，可在任意网站通过 `<video>` 标签播放
- **多清晰度选择**: 返回所有可用清晰度（480P ~ 4K+）
- **API状态监控**: 实时查看服务运行状态

#### 核心端点
- `GET /api/douyin/parse_video?url=DOUYIN_URL` - 解析视频获取4K无水印地址
- `GET /api/douyin/play?url=VIDEO_CDN_URL` - 代理播放（支持CORS外链）
- `GET /api/douyin/status` - API服务状态

#### 版本
- **版本**: `{version}`
- **更新时间**: `{update_time}`
- **环境**: `{environment}`
- **API文档**: `/docs`
"""

docs_url = config.get('API', {}).get('Docs_URL', '/docs')
redoc_url = config.get('API', {}).get('Redoc_URL', '/redoc')

app = FastAPI(
    title="douyin-down-api",
    description=description,
    version=version,
    openapi_tags=tags_metadata,
    docs_url=docs_url,
    redoc_url=redoc_url,
)

# CORS - 允许外链播放
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API router
app.include_router(api_router, prefix="/api")

# Frontend HTML path
FRONTEND_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the Sanity-style frontend"""
    html_path = os.path.join(FRONTEND_PATH, 'index.html')
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="""
    <html><body style="background:#0b0b0b;color:#fff;display:flex;align-items:center;justify-content:center;height:100vh;font-family:sans-serif">
    <p>Frontend not found. Please ensure frontend/index.html exists.</p>
    </body></html>
    """)


# Static files
static_dir = os.path.join(FRONTEND_PATH, 'static')
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


if __name__ == '__main__':
    uvicorn.run(app, host=Host_IP, port=Host_Port)
