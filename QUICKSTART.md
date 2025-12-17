# 快速入门指南

## 5分钟快速上手

### 步骤 1：安装依赖

```bash
cd C:\work_project\important_things\python_backend
pip install -r requirements.txt
```

### 步骤 2：选择运行模式

#### 模式A：虚拟流（无需摄像头）

直接运行：
```bash
python server.py
```

#### 模式B：真实摄像头

```bash
# Windows CMD
set STREAM_MODE=camera
python server.py

# Windows PowerShell
$env:STREAM_MODE="camera"
python server.py
```

### 步骤 3：访问测试页面

在浏览器中打开：**http://localhost:3000**

你会看到：
- ✅ 左眼视频流
- ✅ 右眼视频流
- ✅ 实时帧率
- ✅ 当前运行模式标识

---

## 常用命令速查

| 操作 | 命令 |
|------|------|
| 虚拟流模式 | `python server.py` |
| 摄像头模式 | `set STREAM_MODE=camera && python server.py` (CMD) |
| 指定摄像头 | `set LEFT_CAMERA_INDEX=0 && set RIGHT_CAMERA_INDEX=1 && set STREAM_MODE=camera && python server.py` |
| 开发模式（热重载） | `adev runserver server.py --port 3000` |
| 查看可用摄像头 | `python -c "from camera_capture import list_available_cameras; print(list_available_cameras())"` |

---

## API 端点

| 端点 | 功能 | 示例 |
|------|------|------|
| `GET /` | 测试页面 | http://localhost:3000/ |
| `GET /left` | 左眼 MJPEG 流 | http://localhost:3000/left |
| `GET /right` | 右眼 MJPEG 流 | http://localhost:3000/right |

---

## 配置修改

编辑 `config.py` 修改以下设置：

```python
# 更改端口
PORT = 8080

# 更改分辨率
WIDTH = 1280
HEIGHT = 720

# 更改帧率
FRAME_INTERVAL = 0.033  # 30 FPS

# 更改 JPEG 质量
JPEG_QUALITY = 90
```

---

## 故障排除

| 问题 | 解决方案 |
|------|----------|
| 端口被占用 | 修改 `config.py` 中的 `PORT` |
| 摄像头初始化失败 | 运行 `list_available_cameras()` 检查摄像头索引 |
| 依赖安装失败 | 确保 Python 版本 >= 3.8 |
| 页面空白 | 检查浏览器控制台，确认服务器正在运行 |

---

## 下一步

- 📖 阅读完整文档：`README.md`
- ⚙️ 查看详细配置：`USAGE.md`
- 🎨 自定义测试帧：编辑 `image_generator.py`
- 📷 摄像头高级设置：编辑 `camera_capture.py`

