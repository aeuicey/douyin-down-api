<div align="center">
<h1>douyin-down-api</h1>

🚀 Douyin watermark-free video parsing API — 4K quality, embeddable playback

[English](./README.en.md) | [简体中文](./README.md)

[![GitHub license](https://img.shields.io/github/license/aeuicey/douyin-down-api?style=flat-square)](LICENSE)
[![Release Version](https://img.shields.io/github/v/release/aeuicey/douyin-down-api?style=flat-square)](https://github.com/aeuicey/douyin-down-api/releases/latest)

</div>

---

## Features

- **4K Watermark-Free Parsing** — Automatically extract the highest quality direct playback URL
- **Multi-Quality Selection** — Returns all available resolutions (480P / 720P / 1080P / 2K / 4K)
- **Embeddable Playback** — Proxy endpoint with CORS headers, supports `<video>` tag embedding on any website
- **Visual Frontend** — Dark-themed web UI, paste a link and play instantly
- **RESTful API** — Complete API + Swagger documentation

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Open: `http://localhost:8080` (frontend) / `http://localhost:8080/docs` (API docs)

### Docker

```bash
docker-compose up -d
```

## Core API

| Endpoint | Description |
|---|---|
| `GET /api/douyin/parse_video?url=URL` | Parse video, returns info + quality list + play URL |
| `GET /api/douyin/play?url=CDN_URL` | Video streaming proxy with CORS for embed |
| `GET /api/douyin/status` | API service status |
| `GET /api/douyin/resolve_url?url=URL` | Quick resolve — returns best 4K watermark-free URL |

### Embed Example

```html
<video src="http://your-server/api/douyin/play?url=VIDEO_CDN_URL" controls></video>
```

## Supported URL Formats

- Share text: `7.43 pda:/ ... https://v.douyin.com/xxxxx/`
- Short link: `https://v.douyin.com/xxxxx/`
- Full URL: `https://www.douyin.com/video/xxxxx`

## Project Structure

```
├─app
│  ├─api
│  │  ├─endpoints        # API routes
│  │  └─models           # Response models
│  ├─web                 # (legacy) PyWebIO views
│  └─main.py             # FastAPI entry
├─crawlers
│  ├─base_crawler.py     # Base HTTP client
│  ├─douyin/web          # Douyin web crawler
│  ├─tiktok/web, app     # TikTok crawlers
│  ├─bilibili/web        # Bilibili crawler
│  ├─hybrid              # Hybrid parser
│  └─utils               # Utilities
├─frontend               # Frontend HTML
├─config.yaml            # Main config
├─Dockerfile
└─docker-compose.yml
```

## Configuration

Edit `config.yaml` to change port, domain, etc. Crawler cookie configs are in each crawler subdirectory.

## Credits

Forked from [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API).

## License

[Apache-2.0](LICENSE)
