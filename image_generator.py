"""
图像生成模块
生成带有动态背景色和文本标签的测试图像帧
"""
import io
import time
import colorsys
from datetime import datetime
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont


# 图像配置常量
WIDTH = 640
HEIGHT = 480
JPEG_QUALITY = 80


def hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    """
    将 HSL 颜色转换为 RGB 颜色

    Args:
        h: 色相 (0-360)
        s: 饱和度 (0-100)
        l: 亮度 (0-100)

    Returns:
        RGB 元组 (r, g, b)，每个值在 0-255 范围内
    """
    # 转换为 0-1 范围
    h_normalized = h / 360.0
    s_normalized = s / 100.0
    l_normalized = l / 100.0

    # 使用 colorsys 转换
    r, g, b = colorsys.hls_to_rgb(h_normalized, l_normalized, s_normalized)

    # 转换为 0-255 范围
    return (int(r * 255), int(g * 255), int(b * 255))


def generate_test_frame(text: str) -> bytes:
    """
    生成测试图像帧

    创建一个 640x480 的 JPEG 图像，包含：
    - 动态变化的彩色背景（HSL 色相循环）
    - 中心显示的眼睛标签文本
    - 当前时间戳

    Args:
        text: 要显示的文本标签（如 "LEFT EYE" 或 "RIGHT EYE"）

    Returns:
        JPEG 格式的图像字节数据
    """
    # 创建图像
    img = Image.new('RGB', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)

    # 计算动态背景色（色相随时间循环变化）
    hue = (time.time() * 100) % 360  # 色相 0-360 度循环
    saturation = 70  # 饱和度 70%
    lightness = 50   # 亮度 50%
    bg_color = hsl_to_rgb(hue, saturation, lightness)

    # 填充背景
    draw.rectangle([(0, 0), (WIDTH, HEIGHT)], fill=bg_color)

    # 加载字体（尝试使用系统字体）
    try:
        # Windows 系统字体
        font_large = ImageFont.truetype("arial.ttf", 48)
        font_small = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        try:
            # Linux 系统字体
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
        except OSError:
            # 使用默认字体
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()

    # 绘制主文本标签（居中）
    bbox = draw.textbbox((0, 0), text, font=font_large)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = (WIDTH - text_width) // 2
    text_y = (HEIGHT - text_height) // 2
    draw.text((text_x, text_y), text, fill='white', font=font_large)

    # 绘制时间戳（在主文本下方）
    timestamp = datetime.now().strftime('%H:%M:%S')
    bbox_time = draw.textbbox((0, 0), timestamp, font=font_small)
    time_width = bbox_time[2] - bbox_time[0]
    time_x = (WIDTH - time_width) // 2
    time_y = text_y + text_height + 20
    draw.text((time_x, time_y), timestamp, fill='white', font=font_small)

    # 转换为 JPEG 字节数据
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=JPEG_QUALITY)
    return buffer.getvalue()
