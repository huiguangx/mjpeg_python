# 双目 MJPEG 图片流服务器

基于 Python + aiohttp 的双目视频流服务器，提供左右眼独立的 MJPEG 实时视频流。

## ✨ 功能特性

- 🎥 **双目视频流**: 独立的左眼和右眼 MJPEG 流端点
- ⚡ **异步架构**: 使用 aiohttp 实现高性能异步 I/O
- 🎨 **动态测试帧**: 实时生成带有时间戳和动态背景的测试图像
- 🌐 **CORS 支持**: 支持跨域访问，便于前端集成
- 📱 **响应式测试页面**: 内置美观的 Web 测试界面
- 🔧 **类型提示**: 完整的 Python 类型注解
- 📚 **文档完善**: 详细的代码注释和文档字符串

## 📋 技术规格

| 参数 | 值 |
|------|-----|
| 分辨率 | 640×480 |
| 帧率 | 30 FPS |
| 图像格式 | JPEG |
| JPEG 质量 | 80% |
| 流协议 | MJPEG (multipart/x-mixed-replace) |
| Web 框架 | aiohttp 3.9.1 |
| 图像处理 | Pillow 10.1.0 |
| 默认端口 | 3000 |

## 📦 安装

### 前置要求

- Python 3.8 或更高版本
- pip 包管理器

### 安装步骤

1. **克隆或进入项目目录**
   ```bash
   cd python_backend
   ```

2. **创建虚拟环境（推荐）**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 运行

### 启动服务器

```bash
python server.py
```

启动成功后会显示：

```
============================================================
🚀 MJPEG 流服务器启动中...
============================================================
📍 服务器地址: http://localhost:3000
👁️  左眼流: http://localhost:3000/left
👁️  右眼流: http://localhost:3000/right
🌐 测试页面: http://localhost:3000
============================================================
按 Ctrl+C 停止服务器
```

### 开发模式（自动重载）

使用 aiohttp-devtools 实现热重载：

```bash
adev runserver server.py
```

## 📡 API 端点

### 1. 测试页面
- **URL**: `GET /`
- **描述**: 返回内嵌的 HTML 测试页面
- **响应**: `text/html`

### 2. 左眼视频流
- **URL**: `GET /left`
- **描述**: 提供左眼 MJPEG 视频流
- **响应**: `multipart/x-mixed-replace; boundary=frame`
- **内容**: 显示 "LEFT EYE" 标签的动态视频流

### 3. 右眼视频流
- **URL**: `GET /right`
- **描述**: 提供右眼 MJPEG 视频流
- **响应**: `multipart/x-mixed-replace; boundary=frame`
- **内容**: 显示 "RIGHT EYE" 标签的动态视频流

## 🧪 测试

### 方法 1: 浏览器测试页面

在浏览器中访问：
```
http://localhost:3000
```

### 方法 2: 独立测试页面

在浏览器中打开项目目录下的 `test.html` 文件。

### 方法 3: HTML `<img>` 标签

```html
<!DOCTYPE html>
<html>
<body>
    <h2>左眼</h2>
    <img src="http://localhost:3000/left" width="640" height="480">

    <h2>右眼</h2>
    <img src="http://localhost:3000/right" width="640" height="480">
</body>
</html>
```

### 方法 4: Python 客户端

```python
import requests

# 测试流连接
response = requests.get('http://localhost:3000/left', stream=True)
print(f"状态码: {response.status_code}")
print(f"Content-Type: {response.headers['Content-Type']}")

# 读取前几帧
for i, chunk in enumerate(response.iter_content(chunk_size=1024)):
    if i > 10:
        break
    print(f"接收到数据块 {i}, 大小: {len(chunk)} 字节")
```

### 方法 5: curl 测试

```bash
curl -N http://localhost:3000/left > test_left.mjpeg
curl -N http://localhost:3000/right > test_right.mjpeg
```

## 📁 项目结构

```
python_backend/
├── server.py              # 主服务器文件（aiohttp 应用）
├── image_generator.py     # 图像生成模块（Pillow）
├── requirements.txt       # Python 依赖列表
├── test.html             # 独立测试页面
├── .gitignore            # Git 忽略配置
└── README.md             # 项目文档（本文件）
```

## 🔧 配置选项

可以在 `server.py` 中修改以下配置：

```python
# 服务器端口
PORT = 3000

# 帧率（秒）
FRAME_INTERVAL = 0.033  # 30 FPS
```

可以在 `image_generator.py` 中修改图像参数：

```python
# 图像尺寸
WIDTH = 640
HEIGHT = 480

# JPEG 质量
JPEG_QUALITY = 80
```

## 🔌 客户端集成示例

### Unity (C#)

```csharp
using UnityEngine;
using UnityEngine.Networking;

public class MJPEGStream : MonoBehaviour
{
    private UnityWebRequest request;

    void Start()
    {
        request = UnityWebRequest.Get("http://localhost:3000/left");
        request.SendWebRequest();
    }
}
```

### JavaScript/Fetch

```javascript
async function watchStream() {
    const response = await fetch('http://localhost:3000/left');
    const reader = response.body.getReader();

    while (true) {
        const {done, value} = await reader.read();
        if (done) break;
        // 处理视频帧数据
        console.log('接收到帧数据:', value);
    }
}
```

### OpenCV (Python)

```python
import cv2

cap = cv2.VideoCapture('http://localhost:3000/left')

while True:
    ret, frame = cap.read()
    if not ret:
        break
    cv2.imshow('Left Eye Stream', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

## 🆚 与 Node.js 版本对比

| 特性 | Node.js Backend | Python Backend |
|------|----------------|----------------|
| Web 框架 | Express | aiohttp |
| 图像处理 | node-canvas | Pillow |
| 编程范式 | 回调/Promise | async/await |
| 类型系统 | JavaScript (动态) | Python + 类型提示 |
| 性能 | 单线程事件循环 | 异步 I/O + asyncio |
| 依赖数量 | 3 个 | 5 个 |
| 文件数量 | 1 个主文件 | 2 个主文件（分离模块） |

**功能完全兼容**: Python 版本实现了 Node.js 版本的所有功能。

## 🛠️ 开发指南

### 添加新的视频流端点

```python
async def custom_stream_handler(request: web.Request) -> web.StreamResponse:
    """自定义视频流"""
    return await stream_handler(request, "CUSTOM EYE")

# 在 create_app() 中添加路由
app.router.add_get('/custom', custom_stream_handler)
```

### 替换为真实摄像头

修改 `image_generator.py`：

```python
import cv2

def generate_camera_frame(camera_index: int) -> bytes:
    """从真实摄像头获取帧"""
    cap = cv2.VideoCapture(camera_index)
    ret, frame = cap.read()
    if ret:
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return buffer.tobytes()
    cap.release()
    return b''
```

### 自定义图像内容

在 `image_generator.py` 的 `generate_test_frame()` 函数中修改绘图逻辑：

```python
def generate_test_frame(text: str) -> bytes:
    img = Image.new('RGB', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)

    # 在这里添加自定义绘图代码
    # 例如：叠加图像、添加边框、绘制图形等

    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=JPEG_QUALITY)
    return buffer.getvalue()
```

## 📝 依赖说明

| 包名 | 版本 | 用途 |
|------|------|------|
| aiohttp | 3.9.1 | 异步 Web 服务器框架 |
| aiohttp-cors | 0.7.0 | CORS 跨域支持 |
| Pillow | 10.1.0 | 图像生成和处理 |
| numpy | 1.26.2 | 数值计算（Pillow 依赖） |
| aiohttp-devtools | 1.1.2 | 开发工具（热重载） |

## ⚠️ 注意事项

1. **字体文件**:
   - Windows: 自动使用 `arial.ttf`
   - Linux: 需要安装 DejaVu 字体 (`sudo apt-get install fonts-dejavu`)
   - macOS: 系统自带字体

2. **端口占用**:
   - 默认端口 3000，如被占用请修改 `server.py` 中的 `PORT` 变量

3. **性能优化**:
   - 对于生产环境，建议使用 gunicorn 或 uvicorn 部署
   - 可以调整 `FRAME_INTERVAL` 来控制帧率

4. **资源清理**:
   - 服务器会自动检测客户端断开连接并清理资源
   - 使用 asyncio 的取消机制停止流生成

## 🚀 生产部署

### 使用 gunicorn

```bash
pip install gunicorn aiohttp-gunicorn
gunicorn server:create_app --bind 0.0.0.0:3000 --worker-class aiohttp.GunicornWebWorker
```

### 使用 Docker

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 3000
CMD ["python", "server.py"]
```

构建并运行：

```bash
docker build -t mjpeg-server .
docker run -p 3000:3000 mjpeg-server
```

## 🐛 故障排除

### 问题：无法加载字体

**解决方案**:
```bash
# Linux
sudo apt-get install fonts-dejavu

# 或使用默认字体（已在代码中处理）
```

### 问题：端口被占用

**解决方案**:
```python
# 修改 server.py 中的 PORT 变量
PORT = 8080  # 或其他可用端口
```

### 问题：帧率不稳定

**解决方案**:
```python
# 调整帧间隔
FRAME_INTERVAL = 0.05  # 降低到 20 FPS
```

## 📄 许可证

本项目为教育和开发用途，可自由使用和修改。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题或建议，请通过 GitHub Issues 联系。

---

**移植说明**: 本项目完整移植自 Node.js backend，功能一致，API 兼容。
