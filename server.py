"""
双目 MJPEG 图片流服务器
支持虚拟流和真实摄像头流两种模式
"""
import asyncio
from typing import AsyncIterator, Optional

from aiohttp import web
import aiohttp_cors

from config import config, StreamMode
from image_generator import generate_test_frame

# 延迟导入 camera_capture，避免在 virtual 模式下也要求安装 OpenCV
CameraManager = None  # 类型提示，实际会在需要时导入

# 全局摄像头管理器（仅在摄像头模式下使用）
camera_manager = None


async def generate_virtual_stream(eye_name: str) -> AsyncIterator[bytes]:
    """
    生成虚拟 MJPEG 流（动态彩色测试图像）

    Args:
        eye_name: 眼睛标签名称（"LEFT EYE" 或 "RIGHT EYE"）

    Yields:
        MJPEG 格式的字节数据
    """
    target_frame_time = config.FRAME_INTERVAL  # 目标帧时间（0.033s = 30fps）
    loop = asyncio.get_event_loop()

    while True:
        try:
            frame_start = loop.time()  # 记录帧处理开始时间

            # 生成虚拟测试帧
            frame = generate_test_frame(eye_name)

            # 构造 MJPEG 帧格式
            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n'
                b'Content-Length: ' + str(len(frame)).encode() + b'\r\n'
                b'\r\n' + frame + b'\r\n'
            )

            # 计算帧处理耗时，动态调整sleep时间以保持稳定帧率
            frame_elapsed = loop.time() - frame_start
            sleep_time = max(0, target_frame_time - frame_elapsed)
            await asyncio.sleep(sleep_time)

        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"虚拟流生成错误 ({eye_name}): {e}")
            break


async def generate_camera_stream(eye_name: str) -> AsyncIterator[bytes]:
    """
    生成摄像头 MJPEG 流（真实摄像头画面）

    Args:
        eye_name: 眼睛标签名称（"LEFT EYE" 或 "RIGHT EYE"）

    Yields:
        MJPEG 格式的字节数据
    """
    global camera_manager

    if camera_manager is None:
        print(f"错误：摄像头管理器未初始化 ({eye_name})")
        return

    target_frame_time = config.FRAME_INTERVAL  # 目标帧时间（0.033s = 30fps）
    loop = asyncio.get_event_loop()

    while True:
        try:
            frame_start = loop.time()  # 记录帧处理开始时间

            # 根据眼睛类型获取对应的摄像头帧
            if eye_name == "LEFT EYE":
                frame = camera_manager.get_left_frame(with_label=config.CAMERA_SHOW_LABEL)
            else:  # RIGHT EYE
                frame = camera_manager.get_right_frame(with_label=config.CAMERA_SHOW_LABEL)

            # 如果获取帧失败，使用空帧或跳过
            if frame is None:
                await asyncio.sleep(target_frame_time)
                continue

            # 构造 MJPEG 帧格式
            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n'
                b'Content-Length: ' + str(len(frame)).encode() + b'\r\n'
                b'\r\n' + frame + b'\r\n'
            )

            # 计算帧处理耗时，动态调整sleep时间以保持稳定帧率
            frame_elapsed = loop.time() - frame_start
            sleep_time = max(0, target_frame_time - frame_elapsed)
            await asyncio.sleep(sleep_time)

        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"摄像头流生成错误 ({eye_name}): {e}")
            break


async def generate_mjpeg_stream(eye_name: str) -> AsyncIterator[bytes]:
    """
    根据配置模式生成 MJPEG 流

    自动选择虚拟流或摄像头流

    Args:
        eye_name: 眼睛标签名称（"LEFT EYE" 或 "RIGHT EYE"）

    Yields:
        MJPEG 格式的字节数据
    """
    if config.is_virtual_mode():
        async for chunk in generate_virtual_stream(eye_name):
            yield chunk
    else:  # 摄像头模式
        async for chunk in generate_camera_stream(eye_name):
            yield chunk


async def stream_handler(request: web.Request, eye_name: str) -> web.StreamResponse:
    """
    处理 MJPEG 流请求

    Args:
        request: aiohttp 请求对象
        eye_name: 眼睛标签名称

    Returns:
        流式响应对象
    """
    # 创建流式响应
    response = web.StreamResponse()
    response.headers['Content-Type'] = 'multipart/x-mixed-replace; boundary=frame'
    response.headers['Cache-Control'] = 'no-cache'
    response.headers['Connection'] = 'keep-alive'

    await response.prepare(request)

    # 生成并发送 MJPEG 流
    try:
        async for chunk in generate_mjpeg_stream(eye_name):
            await response.write(chunk)
    except ConnectionResetError:
        print(f"{eye_name} 流连接被客户端重置")
    except Exception as e:
        print(f"{eye_name} 流错误: {e}")
    finally:
        print(f"{eye_name} 流连接关闭")

    return response


async def left_eye_handler(request: web.Request) -> web.StreamResponse:
    """左眼视频流端点"""
    print("左眼流连接建立")
    return await stream_handler(request, "LEFT EYE")


async def right_eye_handler(request: web.Request) -> web.StreamResponse:
    """右眼视频流端点"""
    print("右眼流连接建立")
    return await stream_handler(request, "RIGHT EYE")


async def index_handler(request: web.Request) -> web.Response:
    """
    测试页面端点

    返回内嵌的 HTML 测试页面，展示双目流预览
    """
    # 根据当前模式调整页面标题
    mode_text = "虚拟流" if config.is_virtual_mode() else "摄像头流"

    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>双目MJPEG流测试 - {mode_text}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        h1 {{
            text-align: center;
            color: white;
            margin-bottom: 10px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        .mode-badge {{
            text-align: center;
            margin-bottom: 30px;
        }}
        .mode-badge span {{
            display: inline-block;
            background: {'#10b981' if config.is_camera_mode() else '#f59e0b'};
            color: white;
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 1.1em;
        }}
        .stream-container {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
            gap: 30px;
            margin-bottom: 30px;
        }}
        .stream-box {{
            background: white;
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            transition: transform 0.3s ease;
        }}
        .stream-box:hover {{
            transform: translateY(-5px);
        }}
        .stream-box h2 {{
            margin-bottom: 15px;
            color: #333;
            font-size: 1.5em;
        }}
        .stream-box img {{
            width: 100%;
            height: auto;
            border-radius: 10px;
            background: #f0f0f0;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .info-box {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }}
        .info-box h2 {{
            margin-bottom: 20px;
            color: #333;
        }}
        .api-list {{
            list-style: none;
        }}
        .api-list li {{
            padding: 12px;
            margin-bottom: 10px;
            background: #f8f9fa;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            border-left: 4px solid #667eea;
        }}
        .api-list li a {{
            color: #667eea;
            text-decoration: none;
            font-weight: bold;
        }}
        .api-list li a:hover {{
            text-decoration: underline;
        }}
        .footer {{
            text-align: center;
            color: white;
            margin-top: 30px;
            font-size: 0.9em;
        }}
        @media (max-width: 768px) {{
            .stream-container {{
                grid-template-columns: 1fr;
            }}
            h1 {{
                font-size: 1.8em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>双目MJPEG流测试页面</h1>
        <div class="mode-badge">
            <span>当前模式: {mode_text.upper()}</span>
        </div>

        <div class="stream-container">
            <div class="stream-box">
                <h2>左眼视频流</h2>
                <img src="/left" alt="Left Eye Stream">
            </div>
            <div class="stream-box">
                <h2>右眼视频流</h2>
                <img src="/right" alt="Right Eye Stream">
            </div>
        </div>

        <div class="info-box">
            <h2>API 端点</h2>
            <ul class="api-list">
                <li><strong>测试页面:</strong> <a href="/">http://localhost:{config.PORT}/</a></li>
                <li><strong>左眼流:</strong> <a href="/left">http://localhost:{config.PORT}/left</a></li>
                <li><strong>右眼流:</strong> <a href="/right">http://localhost:{config.PORT}/right</a></li>
            </ul>
        </div>

        <div class="footer">
            <p>Python + aiohttp MJPEG 流服务器 | 30 FPS | 640x480</p>
            <p style="margin-top: 5px;">模式: {mode_text} | 配置: config.py</p>
        </div>
    </div>
</body>
</html>
    """
    return web.Response(text=html_content, content_type='text/html', charset='utf-8')


async def on_startup(app: web.Application):
    """应用启动时的回调"""
    global camera_manager, CameraManager

    # 如果是摄像头模式，初始化摄像头
    if config.is_camera_mode():
        # 延迟导入 CameraManager（只在需要时导入，避免 virtual 模式也要求 OpenCV）
        from camera_capture import CameraManager as CM
        CameraManager = CM

        print("\n初始化摄像头...")
        camera_manager = CameraManager(
            left_index=config.LEFT_CAMERA_INDEX,
            right_index=config.RIGHT_CAMERA_INDEX,
            width=config.WIDTH,
            height=config.HEIGHT,
            jpeg_quality=config.JPEG_QUALITY
        )

        left_ok, right_ok = camera_manager.start()

        if not left_ok and not right_ok:
            print("警告：所有摄像头初始化失败！")
            print("提示：请检查摄像头连接或切换到虚拟模式")
        elif not left_ok:
            print(f"警告：左眼摄像头（索引 {config.LEFT_CAMERA_INDEX}）初始化失败")
        elif not right_ok:
            print(f"警告：右眼摄像头（索引 {config.RIGHT_CAMERA_INDEX}）初始化失败")

        print()


async def on_cleanup(app: web.Application):
    """应用关闭时的回调"""
    global camera_manager

    # 如果是摄像头模式，释放摄像头资源
    if camera_manager:
        print("\n释放摄像头资源...")
        camera_manager.stop()


def create_app() -> web.Application:
    """
    创建并配置 aiohttp 应用

    Returns:
        配置好的 web 应用实例
    """
    app = web.Application()

    # 添加路由
    app.router.add_get('/', index_handler)
    app.router.add_get('/left', left_eye_handler)
    app.router.add_get('/right', right_eye_handler)

    # 配置 CORS（允许所有来源）
    cors = aiohttp_cors.setup(app, defaults={
        "*": aiohttp_cors.ResourceOptions(
            allow_credentials=True,
            expose_headers="*",
            allow_headers="*",
            allow_methods=["GET"]
        )
    })

    # 为所有路由启用 CORS
    for route in list(app.router.routes()):
        cors.add(route)

    # 注册启动和清理回调
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)

    return app


def main():
    """主函数：启动服务器"""
    print("=" * 60)
    print("MJPEG 流服务器启动中...")
    print("=" * 60)

    # 打印配置信息
    config.print_config()

    print(f"服务器地址: http://localhost:{config.PORT}")
    print(f"左眼流: http://localhost:{config.PORT}/left")
    print(f"右眼流: http://localhost:{config.PORT}/right")
    print(f"测试页面: http://localhost:{config.PORT}")
    print("=" * 60)
    print("按 Ctrl+C 停止服务器\n")

    # 创建并运行应用
    app = create_app()
    web.run_app(app, host=config.HOST, port=config.PORT)


if __name__ == '__main__':
    main()
