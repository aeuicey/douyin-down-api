# ==============================================================================
# douyin-down-api - V5.0
# 抖音4K无水印视频解析 + 外链播放
# ==============================================================================

from app.main import Host_IP, Host_Port
import uvicorn

if __name__ == '__main__':
    uvicorn.run('app.main:app', host=Host_IP, port=Host_Port, reload=True, log_level="info")
