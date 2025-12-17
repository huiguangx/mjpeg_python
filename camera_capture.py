"""
摄像头捕获模块
使用 OpenCV 从真实摄像头获取视频帧
"""
import cv2
import threading
from typing import Optional, Tuple
import numpy as np


class CameraCapture:
    """
    摄像头捕获类

    使用 OpenCV 捕获摄像头视频流，支持多线程读取以提高性能
    """

    def __init__(self, camera_index: int = 0, width: int = 640, height: int = 480, jpeg_quality: int = 80):
        """
        初始化摄像头捕获

        Args:
            camera_index: 摄像头索引（0 为默认摄像头，1、2 为外接摄像头）
            width: 图像宽度
            height: 图像高度
            jpeg_quality: JPEG 压缩质量（0-100）
        """
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.jpeg_quality = jpeg_quality

        self.cap: Optional[cv2.VideoCapture] = None
        self.frame: Optional[np.ndarray] = None
        self.is_running = False
        self.lock = threading.Lock()
        self.thread: Optional[threading.Thread] = None

    def start(self) -> bool:
        """
        启动摄像头捕获

        Returns:
            是否成功启动
        """
        import time

        try:
            # 打开摄像头
            self.cap = cv2.VideoCapture(self.camera_index)

            if not self.cap.isOpened():
                print(f"错误：无法打开摄像头 {self.camera_index}")
                return False

            # 设置分辨率
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

            # 等待设置生效
            time.sleep(0.3)

            # 获取实际分辨率
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"摄像头 {self.camera_index} 已打开，分辨率：{actual_width}x{actual_height}")

            # 尝试读取第一帧，验证摄像头工作正常
            ret, test_frame = self.cap.read()
            if not ret:
                print(f"警告：摄像头 {self.camera_index} 无法读取帧")
                # 继续尝试，可能后续会成功

            # 启动后台线程持续读取帧
            self.is_running = True
            self.thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.thread.start()

            return True

        except Exception as e:
            print(f"启动摄像头 {self.camera_index} 失败: {e}")
            return False

    def _capture_loop(self):
        """后台线程：持续从摄像头读取帧"""
        while self.is_running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    with self.lock:
                        self.frame = frame

    def get_frame(self) -> Optional[bytes]:
        """
        获取当前帧的 JPEG 字节数据

        Returns:
            JPEG 格式的图像字节数据，如果获取失败则返回 None
        """
        with self.lock:
            if self.frame is None:
                return None

            # 调整分辨率（如果需要）
            if self.frame.shape[1] != self.width or self.frame.shape[0] != self.height:
                frame = cv2.resize(self.frame, (self.width, self.height))
            else:
                frame = self.frame

            # 编码为 JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])

            if ret:
                return buffer.tobytes()
            else:
                return None

    def get_frame_with_info(self, text: str) -> Optional[bytes]:
        """
        获取带有文本信息的帧

        Args:
            text: 要叠加的文本（如 "LEFT EYE" 或 "RIGHT EYE"）

        Returns:
            带文本的 JPEG 格式图像字节数据
        """
        with self.lock:
            if self.frame is None:
                return None

            # 复制帧以避免修改原始数据
            frame = self.frame.copy()

            # 调整分辨率
            if frame.shape[1] != self.width or frame.shape[0] != self.height:
                frame = cv2.resize(frame, (self.width, self.height))

            # 叠加文本
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 1.5
            font_thickness = 3

            # 获取文本尺寸
            (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, font_thickness)

            # 计算文本位置（居中）
            x = (self.width - text_width) // 2
            y = (self.height + text_height) // 2

            # 绘制文本背景（半透明黑色矩形）
            overlay = frame.copy()
            cv2.rectangle(overlay,
                         (x - 10, y - text_height - 10),
                         (x + text_width + 10, y + baseline + 10),
                         (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

            # 绘制白色文本
            cv2.putText(frame, text, (x, y), font, font_scale, (255, 255, 255), font_thickness, cv2.LINE_AA)

            # 编码为 JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])

            if ret:
                return buffer.tobytes()
            else:
                return None

    def stop(self):
        """停止摄像头捕获"""
        self.is_running = False

        if self.thread:
            self.thread.join(timeout=2.0)

        if self.cap:
            self.cap.release()
            print(f"摄像头 {self.camera_index} 已关闭")

    def is_available(self) -> bool:
        """
        检查摄像头是否可用

        Returns:
            摄像头是否正常工作
        """
        return self.is_running and self.cap is not None and self.cap.isOpened()


class CameraManager:
    """
    摄像头管理器

    管理多个摄像头设备，用于双目视觉应用
    支持：
    1. 两个独立的摄像头（left_index 和 right_index 不同）
    2. 单个并排双目摄像头（自动检测并切分）
    """

    def __init__(self, left_index: int = 0, right_index: int = 1,
                 width: int = 640, height: int = 480, jpeg_quality: int = 80):
        """
        初始化摄像头管理器

        Args:
            left_index: 左眼摄像头索引
            right_index: 右眼摄像头索引
            width: 图像宽度
            height: 图像高度
            jpeg_quality: JPEG 压缩质量
        """
        self.target_width = width
        self.target_height = height
        self.jpeg_quality = jpeg_quality
        self.is_side_by_side = False  # 是否是并排双目

        # 检测是否是并排双目摄像头
        self._detect_stereo_mode(left_index, right_index)

        if self.is_side_by_side:
            # 并排双目：只使用一个摄像头，但读取原始分辨率
            print(f"检测到并排双目摄像头，将从摄像头 {left_index} 切分左右眼")
            self.camera = CameraCapture(left_index, self.raw_width, self.raw_height, jpeg_quality)
            self.left_camera = None
            self.right_camera = None
        else:
            # 独立双摄：使用两个独立的摄像头
            print(f"使用独立双摄模式：左眼={left_index}, 右眼={right_index}")
            self.camera = None
            self.left_camera = CameraCapture(left_index, width, height, jpeg_quality)
            self.right_camera = CameraCapture(right_index, width, height, jpeg_quality)

    def _detect_stereo_mode(self, left_index: int, right_index: int):
        """检测摄像头模式（并排双目 vs 独立双摄）"""
        import time

        # 尝试打开左眼摄像头（不设置任何分辨率，使用默认值）
        cap = cv2.VideoCapture(left_index)
        if not cap.isOpened():
            self.is_side_by_side = False
            return

        # 等待摄像头稳定
        time.sleep(0.3)

        # 读取一帧检查默认分辨率
        ret, frame = cap.read()
        if not ret:
            cap.release()
            self.is_side_by_side = False
            return

        height, width = frame.shape[:2]
        aspect_ratio = width / height

        print(f"检测到摄像头默认分辨率：{width}x{height}，宽高比 {aspect_ratio:.2f}")

        # 如果宽高比 > 2.0，说明是并排双目
        if aspect_ratio > 2.0:
            self.is_side_by_side = True
            # 并排双目：使用目标分辨率的两倍宽度
            self.raw_width = self.target_width * 2
            self.raw_height = self.target_height
            print(f"识别为并排双目摄像头")
            print(f"将请求分辨率：{self.raw_width}x{self.raw_height}")
        else:
            self.is_side_by_side = False

        cap.release()

        # 释放后等待一下，确保摄像头完全释放
        time.sleep(0.5)

    def start(self) -> Tuple[bool, bool]:
        """
        启动所有摄像头

        Returns:
            (左眼摄像头是否成功, 右眼摄像头是否成功)
        """
        if self.is_side_by_side:
            # 并排双目：只启动一个摄像头
            ok = self.camera.start()
            return ok, ok
        else:
            # 独立双摄：启动两个摄像头
            left_ok = self.left_camera.start()
            right_ok = self.right_camera.start()
            return left_ok, right_ok

    def stop(self):
        """停止所有摄像头"""
        if self.is_side_by_side:
            if self.camera:
                self.camera.stop()
        else:
            if self.left_camera:
                self.left_camera.stop()
            if self.right_camera:
                self.right_camera.stop()

    def _split_and_encode_frame(self, is_left: bool, with_label: bool) -> Optional[bytes]:
        """
        从并排双目画面中切分并编码左眼或右眼帧

        Args:
            is_left: True 获取左眼，False 获取右眼
            with_label: 是否叠加标签

        Returns:
            JPEG 图像字节数据
        """
        with self.camera.lock:
            if self.camera.frame is None:
                return None

            frame = self.camera.frame.copy()
            height, width = frame.shape[:2]

            # 切分左右眼
            if is_left:
                cropped = frame[0:height, 0:width//2]  # 左半部分
                label = "LEFT EYE"
            else:
                cropped = frame[0:height, width//2:width]  # 右半部分
                label = "RIGHT EYE"

            # 调整到目标分辨率
            if cropped.shape[1] != self.target_width or cropped.shape[0] != self.target_height:
                cropped = cv2.resize(cropped, (self.target_width, self.target_height))

            # 叠加标签
            if with_label:
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 1.5
                font_thickness = 3

                # 获取文本尺寸
                (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, font_thickness)

                # 计算文本位置（居中）
                x = (self.target_width - text_width) // 2
                y = (self.target_height + text_height) // 2

                # 绘制文本背景
                overlay = cropped.copy()
                cv2.rectangle(overlay,
                             (x - 10, y - text_height - 10),
                             (x + text_width + 10, y + baseline + 10),
                             (0, 0, 0), -1)
                cv2.addWeighted(overlay, 0.5, cropped, 0.5, 0, cropped)

                # 绘制白色文本
                cv2.putText(cropped, label, (x, y), font, font_scale, (255, 255, 255), font_thickness, cv2.LINE_AA)

            # 编码为 JPEG
            ret, buffer = cv2.imencode('.jpg', cropped, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])

            if ret:
                return buffer.tobytes()
            else:
                return None

    def get_left_frame(self, with_label: bool = True) -> Optional[bytes]:
        """
        获取左眼摄像头帧

        Args:
            with_label: 是否叠加 "LEFT EYE" 标签

        Returns:
            JPEG 图像字节数据
        """
        if self.is_side_by_side:
            # 并排双目：从合并画面中切分左眼
            return self._split_and_encode_frame(is_left=True, with_label=with_label)
        else:
            # 独立双摄：直接获取左眼摄像头
            if with_label:
                return self.left_camera.get_frame_with_info("LEFT EYE")
            else:
                return self.left_camera.get_frame()

    def get_right_frame(self, with_label: bool = True) -> Optional[bytes]:
        """
        获取右眼摄像头帧

        Args:
            with_label: 是否叠加 "RIGHT EYE" 标签

        Returns:
            JPEG 图像字节数据
        """
        if self.is_side_by_side:
            # 并排双目：从合并画面中切分右眼
            return self._split_and_encode_frame(is_left=False, with_label=with_label)
        else:
            # 独立双摄：直接获取右眼摄像头
            if with_label:
                return self.right_camera.get_frame_with_info("RIGHT EYE")
            else:
                return self.right_camera.get_frame()

    def is_ready(self) -> bool:
        """
        检查是否至少有一个摄像头可用

        Returns:
            是否有摄像头正常工作
        """
        if self.is_side_by_side:
            return self.camera.is_available()
        else:
            return self.left_camera.is_available() or self.right_camera.is_available()


def list_available_cameras(max_check: int = 5) -> list:
    """
    列出系统中可用的摄像头

    Args:
        max_check: 最多检查的摄像头数量

    Returns:
        可用摄像头索引列表
    """
    available = []

    for i in range(max_check):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            cap.release()

    return available
