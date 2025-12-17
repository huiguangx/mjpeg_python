# 使用指南 - 双目 MJPEG 流服务器

## 🎯 两种运行模式

本服务器支持两种运行模式：

### 1. 虚拟流模式（默认）

生成动态彩色测试图像，无需摄像头硬件。

**特点：**
- 动态 HSL 颜色背景
- 实时时间戳
- 眼睛标签文本
- 适合开发和测试

**启动方式：**
```bash
python server.py
```

或显式指定：
```bash
# Windows CMD
set STREAM_MODE=virtual
python server.py

# Windows PowerShell
$env:STREAM_MODE="virtual"
python server.py

# Linux/Mac
STREAM_MODE=virtual python server.py
```

### 2. 摄像头模式

从真实摄像头获取视频流。

**特点：**
- 使用 OpenCV 捕获摄像头
- 支持双目摄像头（左眼+右眼）
- 可叠加标签文本
- 多线程高性能读取

**启动方式：**
```bash
# Windows CMD
set STREAM_MODE=camera
python server.py

# Windows PowerShell
$env:STREAM_MODE="camera"
python server.py

# Linux/Mac
STREAM_MODE=camera python server.py
```

## 📷 摄像头配置

### 检查可用摄像头

运行此脚本查看系统中的摄像头：

```python
python -c "from camera_capture import list_available_cameras; print('可用摄像头:', list_available_cameras())"
```

输出示例：
```
可用摄像头: [0, 1]
```

### 配置摄像头索引

**方法1：环境变量（推荐）**

```bash
# Windows CMD
set LEFT_CAMERA_INDEX=0
set RIGHT_CAMERA_INDEX=1
set STREAM_MODE=camera
python server.py

# Windows PowerShell
$env:LEFT_CAMERA_INDEX="0"
$env:RIGHT_CAMERA_INDEX="1"
$env:STREAM_MODE="camera"
python server.py

# Linux/Mac
LEFT_CAMERA_INDEX=0 RIGHT_CAMERA_INDEX=1 STREAM_MODE=camera python server.py
```

**方法2：修改 config.py**

编辑 `config.py` 文件：

```python
class Config:
    # ...

    # 摄像头配置
    LEFT_CAMERA_INDEX = 0   # 改为你的左眼摄像头索引
    RIGHT_CAMERA_INDEX = 1  # 改为你的右眼摄像头索引

    STREAM_MODE = StreamMode.CAMERA  # 默认使用摄像头模式
```

### 单摄像头模式

如果只有一个摄像头，可以让左右眼使用同一个：

```bash
# 两个流都使用摄像头 0
set LEFT_CAMERA_INDEX=0
set RIGHT_CAMERA_INDEX=0
set STREAM_MODE=camera
python server.py
```

## ⚙️ 高级配置

### 修改分辨率

编辑 `config.py`：

```python
class Config:
    WIDTH = 1280  # 宽度
    HEIGHT = 720  # 高度
```

### 修改帧率

编辑 `config.py`：

```python
class Config:
    FRAME_INTERVAL = 0.033  # 30 FPS
    # FRAME_INTERVAL = 0.016  # 60 FPS (不推荐)
    # FRAME_INTERVAL = 0.05   # 20 FPS
```

### 修改 JPEG 质量

编辑 `config.py`：

```python
class Config:
    JPEG_QUALITY = 80  # 0-100，数值越高质量越好但数据量越大
```

### 关闭摄像头标签

如果不想在摄像头流上显示 "LEFT EYE" / "RIGHT EYE" 标签：

编辑 `config.py`：

```python
class Config:
    CAMERA_SHOW_LABEL = False  # 关闭标签
```

## 🚀 快速启动命令

### 虚拟流模式（默认）

```bash
cd C:\work_project\important_things\python_backend
python server.py
```

### 摄像头模式（单摄像头）

```bash
cd C:\work_project\important_things\python_backend

# Windows CMD
set STREAM_MODE=camera && set LEFT_CAMERA_INDEX=0 && set RIGHT_CAMERA_INDEX=0 && python server.py

# Windows PowerShell
$env:STREAM_MODE="camera"; $env:LEFT_CAMERA_INDEX="0"; $env:RIGHT_CAMERA_INDEX="0"; python server.py
```

### 摄像头模式（双摄像头）

```bash
cd C:\work_project\important_things\python_backend

# Windows CMD
set STREAM_MODE=camera && set LEFT_CAMERA_INDEX=0 && set RIGHT_CAMERA_INDEX=1 && python server.py

# Windows PowerShell
$env:STREAM_MODE="camera"; $env:LEFT_CAMERA_INDEX="0"; $env:RIGHT_CAMERA_INDEX="1"; python server.py
```

## 📊 性能优化

### 降低 CPU 使用率

1. **降低帧率**：修改 `FRAME_INTERVAL` 为更大的值
2. **降低分辨率**：减小 `WIDTH` 和 `HEIGHT`
3. **降低 JPEG 质量**：减小 `JPEG_QUALITY`

### 提高响应速度

摄像头模式使用后台线程持续读取，已经做了优化。如需进一步优化：

1. 使用更快的摄像头（USB 3.0）
2. 减小分辨率
3. 确保 CPU 资源充足

## ❓ 常见问题

### Q: 摄像头模式启动后显示"摄像头初始化失败"

**A:** 可能原因：
1. 摄像头索引错误 - 运行检查脚本查看可用摄像头
2. 摄像头被其他程序占用 - 关闭其他使用摄像头的应用
3. 没有摄像头权限 - 检查系统隐私设置
4. OpenCV 未正确安装 - 运行 `pip install opencv-python`

### Q: 只有一个摄像头初始化成功

**A:** 这是正常的，服务器会继续运行。未初始化的摄像头流将显示空白或黑屏。

### Q: 如何切换回虚拟流模式？

**A:** 两种方式：
1. 不设置 `STREAM_MODE` 环境变量（默认虚拟模式）
2. 设置 `STREAM_MODE=virtual`

### Q: 摄像头画面上下颠倒或镜像

**A:** 编辑 `camera_capture.py`，在 `get_frame_with_info()` 方法中添加：

```python
# 垂直翻转
frame = cv2.flip(frame, 0)

# 水平翻转（镜像）
frame = cv2.flip(frame, 1)

# 水平+垂直翻转（旋转180度）
frame = cv2.flip(frame, -1)
```

### Q: 如何查看当前运行模式？

**A:** 启动服务器时会在命令行显示当前配置，包括运行模式。或访问 http://localhost:3000/ 查看页面标题。

## 📝 配置文件完整说明

`config.py` 中的所有配置项：

```python
class Config:
    # 服务器配置
    HOST = '0.0.0.0'               # 监听地址
    PORT = 3000                     # 监听端口

    # 流模式（virtual 或 camera）
    STREAM_MODE = StreamMode.VIRTUAL

    # 图像配置
    WIDTH = 640                     # 图像宽度
    HEIGHT = 480                    # 图像高度
    JPEG_QUALITY = 80              # JPEG 质量（0-100）
    FRAME_INTERVAL = 0.033         # 帧间隔（秒）

    # 摄像头配置
    LEFT_CAMERA_INDEX = 0          # 左眼摄像头索引
    RIGHT_CAMERA_INDEX = 1         # 右眼摄像头索引
    CAMERA_SHOW_LABEL = True       # 是否显示标签

    # 虚拟流配置
    VIRTUAL_COLOR_SPEED = 100      # 颜色变化速度
```

## 🔧 开发建议

- **开发阶段**：使用虚拟流模式，无需摄像头硬件
- **集成测试**：使用摄像头模式，验证真实硬件兼容性
- **性能测试**：监控 CPU 使用率，根据需要调整参数
- **生产部署**：根据实际需求选择合适的模式和配置

## 📞 技术支持

遇到问题？查看主 README.md 或提交 Issue。
