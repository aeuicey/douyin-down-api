<div align="center">
<h1>douyin-down-api</h1>

🚀 抖音无水印视频解析API — 支持4K画质、外链播放

[English](./README.en.md) | [简体中文](./README.md)

[![GitHub license](https://img.shields.io/github/license/aeuicey/douyin-down-api?style=flat-square)](LICENSE)
[![Release Version](https://img.shields.io/github/v/release/aeuicey/douyin-down-api?style=flat-square)](https://github.com/aeuicey/douyin-down-api/releases/latest)

</div>

---

## 功能

- **4K无水印解析** — 自动提取最高画质直接播放地址
- **多清晰度选择** — 返回所有可用清晰度（480P / 720P / 1080P / 2K / 4K）
- **外链播放** — 通过代理端点 + CORS头，支持 `<video>` 标签嵌入任意网站
- **可视化前端** — 暗色主题Web界面，输入链接即解析播放
- **API服务** — 完整的 RESTful API + Swagger 文档

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080
```

打开: `http://localhost:8080` (前端) / `http://localhost:8080/docs` (API文档)

### Docker

```bash
docker-compose up -d
```

## 核心API

| 端点 | 说明 |
|---|---|
| `GET /api/douyin/parse_video?url=URL` | 解析抖音视频，返回视频信息 + 多清晰度列表 + 播放地址 |
| `GET /api/douyin/play?url=CDN_URL` | 代理播放流，支持外链 `<video>` 标签 |
| `GET /api/douyin/status` | API服务运行状态 |
| `GET /api/douyin/resolve_url?url=URL` | 快捷接口，直接返回最佳4K无水印播放URL |

### 外链嵌入示例

```html
<video src="http://your-server/api/douyin/play?url=VIDEO_CDN_URL" controls></video>
```

## 支持的链接格式

- 抖音分享口令: `7.43 pda:/ ... https://v.douyin.com/xxxxx/`
- 抖音短链: `https://v.douyin.com/xxxxx/`
- 抖音完整链接: `https://www.douyin.com/video/xxxxx`

## 项目结构

```
├─app
│  ├─api
│  │  ├─endpoints        # API 路由
│  │  └─models           # 响应模型
│  ├─web                 # (保留) PyWebIO视面
│  └─main.py             # FastAPI 入口
├─crawlers
│  ├─base_crawler.py     # 基本HTTP客户端
│  ├─douyin/web          # 抖音Web爬虫
│  ├─tiktok/web, app     # TikTok爬虫
│  ├─bilibili/web        # B站爬虫
│  ├─hybrid              # 混合解析
│  └─utils               # 工具函数
├─frontend               # 前端HTML
├─config.yaml            # 主配置
├─Dockerfile
└─docker-compose.yml
```

## 配置

编辑 `config.yaml` 修改端口、域名等设置。爬虫Cookie配置在各爬虫子目录的 `config.yaml` 中。

## 致谢

基于 [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) 修改。

## License

[Apache-2.0](LICENSE)
