"""
Douyin 增强 API 端点 - 支持4K无水印视频解析、视频代理外链播放
"""
import time
import httpx
import re
from urllib.parse import unquote, urlparse, parse_qs

from fastapi import APIRouter, Query, Request, HTTPException
from fastapi.responses import StreamingResponse, RedirectResponse, JSONResponse
from starlette.requests import ClientDisconnect

from app.api.models.APIResponseModel import ResponseModel, ErrorResponseModel
from crawlers.douyin.web.web_crawler import DouyinWebCrawler
from crawlers.hybrid.hybrid_crawler import HybridCrawler

router = APIRouter()
DouyinWebCrawler = DouyinWebCrawler()
HybridCrawler = HybridCrawler()

# API启动时间
START_TIME = time.time()


@router.get("/parse_video",
            summary="解析抖音视频链接，获取4K无水印播放地址")
async def parse_douyin_video(
    request: Request,
    url: str = Query(..., description="抖音视频链接或分享文本"),
):
    """
    解析抖音视频，返回视频信息 + 多清晰度无水印直链 + 可用于外链播放的代理地址
    
    ### 参数:
    - url: 抖音视频链接（支持短链、分享文本、完整链接）
    
    ### 返回:
    - video_info: 视频基本信息
    - quality_list: 多清晰度列表
    - best_quality: 最高清画质（4K）
    - play_url: 可通过 <video> 标签直接播放的代理地址
    - embed_html: 可用于外链嵌入的 HTML 代码
    """
    try:
        data = await HybridCrawler.hybrid_parsing_single_video(url=url, minimal=True)
        
        if data.get('platform') != 'douyin':
            return ResponseModel(
                code=400,
                router=request.url.path,
                data={"error": "仅支持抖音视频链接"}
            )
        
        video_data = data.get('video_data', {})
        quality_list = video_data.get('quality_list', [])
        best_quality = video_data.get('best_quality', {})
        
        # 生成代理播放地址
        proxy_base = str(request.base_url).rstrip('/')
        
        nwm_url_hq = video_data.get('nwm_video_url_HQ', '')
        play_url = f"{proxy_base}/api/douyin/play?url={nwm_url_hq}" if nwm_url_hq else None
        
        # 4K播放地址
        best_nwm_url = best_quality.get('nwm_url', nwm_url_hq)
        play_url_4k = f"{proxy_base}/api/douyin/play?url={best_nwm_url}" if best_nwm_url else play_url
        
        result = {
            'video_info': {
                'video_id': data.get('video_id'),
                'desc': data.get('desc'),
                'create_time': data.get('create_time'),
                'author': data.get('author'),
                'music': data.get('music'),
                'statistics': data.get('statistics'),
                'cover': data.get('cover_data', {}).get('cover'),
                'duration': video_data.get('duration', 0),
            },
            'quality_list': quality_list,
            'best_quality': best_quality,
            'play_url': play_url_4k,
            'embed_html': f'<video src="{play_url_4k}" controls width="100%" style="max-width:720px" poster="{data.get("cover_data", {}).get("cover", "")}"></video>' if play_url_4k else None,
            'watermark_free': True,
        }
        
        return ResponseModel(code=200, router=request.url.path, data=result)
    
    except Exception as e:
        status_code = 400
        detail = ErrorResponseModel(
            code=status_code,
            router=request.url.path,
            params=dict(request.query_params),
        )
        raise HTTPException(status_code=status_code, detail=detail.dict())


@router.get("/play",
            summary="视频代理播放 - 支持外链引用")
async def proxy_video_play(
    request: Request,
    url: str = Query(..., description="抖音视频CDN地址"),
):
    """
    代理抖音视频流，添加 CORS 头以支持外链播放
    
    ### 使用方式:
    将此地址作为 `<video>` 标签的 src 属性即可在任何网站播放
    
    ### 示例:
    ```
    <video src="https://your-domain/api/douyin/play?url=VIDEO_CDN_URL" controls></video>
    ```
    """
    if not url:
        raise HTTPException(status_code=400, detail="缺少 url 参数")
    
    target_url = unquote(url)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "Referer": "https://www.douyin.com/",
        "Origin": "https://www.douyin.com",
    }
    
    try:
        async def stream_video():
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                async with client.stream("GET", target_url, headers=headers) as response:
                    async for chunk in response.aiter_bytes(chunk_size=1024 * 1024):
                        yield chunk
        
        return StreamingResponse(
            stream_video(),
            media_type="video/mp4",
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, OPTIONS",
                "Access-Control-Allow-Headers": "*",
                "Cache-Control": "public, max-age=3600",
                "Accept-Ranges": "bytes",
                "Content-Disposition": "inline",
            }
        )
    
    except ClientDisconnect:
        pass
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"视频代理失败: {str(e)}")


@router.options("/play",
                summary="CORS 预检请求")
async def proxy_video_play_options():
    """处理 CORS 预检请求"""
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )


@router.get("/status",
            summary="API 服务状态")
async def api_status(request: Request):
    """
    获取 API 服务运行状态信息
    """
    uptime = time.time() - START_TIME
    hours, remainder = divmod(int(uptime), 3600)
    minutes, seconds = divmod(remainder, 60)
    
    return ResponseModel(
        code=200,
        router=request.url.path,
        data={
            'status': 'running',
            'version': 'V5.0.0',
            'uptime': f"{hours}h {minutes}m {seconds}s",
            'uptime_seconds': round(uptime, 2),
            'platforms': ['douyin'],
            'features': [
                '4K无码水印视频解析',
                '多清晰度选择',
                '视频代理外链播放',
                'API状态监控',
            ],
            'endpoints': {
                'parse_video': '/api/douyin/parse_video?url=DOUYIN_URL',
                'proxy_play': '/api/douyin/play?url=VIDEO_CDN_URL',
                'api_status': '/api/douyin/status',
            }
        }
    )


@router.get("/resolve_url",
            summary="快捷解析 - 直接返回最佳无水印播放URL")
async def resolve_direct_play_url(
    request: Request,
    url: str = Query(..., description="抖音视频链接"),
):
    """
    快捷接口：输入抖音链接，直接返回可用于播放的最佳4K无水印地址
    
    适合第三方程序调用，返回纯播放URL
    """
    try:
        data = await HybridCrawler.hybrid_parsing_single_video(url=url, minimal=True)
        
        if data.get('platform') != 'douyin':
            return ResponseModel(code=400, router=request.url.path, data={"error": "仅支持抖音视频链接"})
        
        video_data = data.get('video_data', {})
        quality_list = video_data.get('quality_list', [])
        
        if quality_list:
            best_url = quality_list[0].get('nwm_url', video_data.get('nwm_video_url_HQ', ''))
        else:
            best_url = video_data.get('nwm_video_url_HQ', '')
        
        proxy_base = str(request.base_url).rstrip('/')
        play_url = f"{proxy_base}/api/douyin/play?url={best_url}" if best_url else None
        
        return ResponseModel(
            code=200,
            router=request.url.path,
            data={
                'direct_url': best_url,
                'play_url': play_url,
                'video_id': data.get('video_id'),
                'desc': data.get('desc'),
                'cover': data.get('cover_data', {}).get('cover'),
            }
        )
    
    except Exception as e:
        status_code = 400
        detail = ErrorResponseModel(
            code=status_code,
            router=request.url.path,
            params=dict(request.query_params),
        )
        raise HTTPException(status_code=status_code, detail=detail.dict())
