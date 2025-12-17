"""
配置文件
定义服务器的各种配置选项
"""
import os
from enum import Enum


class StreamMode(Enum):
    """流模式枚举"""
    VIRTUAL = "virtual"      # 虚拟测试流（动态生成的彩色图像）
    CAMERA = "camera"        # 真实摄像头流


class Config:
    """服务器配置类"""

    # ========== 服务器配置 ==========
    HOST = '0.0.0.0'
    PORT = 3000

    # ========== 流模式配置 ==========
    # 可以通过环境变量 STREAM_MODE 设置
    # 值: "virtual" 或 "camera"
    # STREAM_MODE = StreamMode(os.getenv('STREAM_MODE', 'virtual'))
    STREAM_MODE = StreamMode(os.getenv('STREAM_MODE', 'camera'))

    # ========== 图像配置 ==========
    # 注意：对于并排双目摄像头，这是单眼的目标分辨率
    # 摄像头支持 2560x720（并排），切分后每眼是 1280x720
    WIDTH = 1280   # 单眼宽度（从 2560 切分）
    HEIGHT = 720   # 高度
    JPEG_QUALITY = 80
    FRAME_INTERVAL = 0.033  # 30 FPS (约 33ms)

    # ========== 摄像头配置 ==========
    # 左眼摄像头索引（通常是内置摄像头）
    LEFT_CAMERA_INDEX = int(os.getenv('LEFT_CAMERA_INDEX', '0'))

    # 右眼摄像头索引（通常是外接摄像头）
    RIGHT_CAMERA_INDEX = int(os.getenv('RIGHT_CAMERA_INDEX', '1'))

    # 是否在摄像头帧上叠加标签
    CAMERA_SHOW_LABEL = True

    # ========== 虚拟流配置 ==========
    # HSL 颜色动态变化速度（数值越大变化越快）
    VIRTUAL_COLOR_SPEED = 100

    @classmethod
    def is_virtual_mode(cls) -> bool:
        """判断是否为虚拟模式"""
        return cls.STREAM_MODE == StreamMode.VIRTUAL

    @classmethod
    def is_camera_mode(cls) -> bool:
        """判断是否为摄像头模式"""
        return cls.STREAM_MODE == StreamMode.CAMERA

    @classmethod
    def print_config(cls):
        """打印当前配置"""
        print("\n" + "=" * 60)
        print("服务器配置")
        print("=" * 60)
        print(f"地址: {cls.HOST}:{cls.PORT}")
        print(f"流模式: {cls.STREAM_MODE.value.upper()}")
        print(f"分辨率: {cls.WIDTH}x{cls.HEIGHT}")
        print(f"帧率: {int(1/cls.FRAME_INTERVAL)} FPS")
        print(f"JPEG 质量: {cls.JPEG_QUALITY}%")

        if cls.is_camera_mode():
            print("-" * 60)
            print("摄像头配置:")
            print(f"  左眼摄像头索引: {cls.LEFT_CAMERA_INDEX}")
            print(f"  右眼摄像头索引: {cls.RIGHT_CAMERA_INDEX}")
            print(f"  显示标签: {'是' if cls.CAMERA_SHOW_LABEL else '否'}")

        print("=" * 60 + "\n")


# 创建全局配置实例
config = Config()
