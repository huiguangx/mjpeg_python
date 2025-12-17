"""
检测摄像头的原生分辨率（不设置任何限制）
"""
import cv2

def detect_native_resolution(camera_index=0):
    """检测摄像头的原生分辨率"""
    print(f"\n正在检测摄像头 {camera_index} 的原生分辨率...")
    print("=" * 60)

    # 打开摄像头，不设置任何分辨率
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print(f"无法打开摄像头 {camera_index}")
        return None

    # 直接读取一帧，看默认分辨率是多少
    ret, frame = cap.read()

    if not ret:
        print("无法读取画面")
        cap.release()
        return None

    h, w = frame.shape[:2]
    print(f"\n>> 原生分辨率（未设置任何限制）: {w} x {h}")

    # 获取摄像头报告的分辨率
    reported_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    reported_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f">> OpenCV报告的分辨率: {reported_width} x {reported_height}")

    # 计算宽高比
    aspect_ratio = w / h
    print(f">> 宽高比: {aspect_ratio:.2f}")

    # 判断类型
    if aspect_ratio > 2.0:
        print(f"\n>> 这是并排双目摄像头！")
        print(f"   单眼分辨率: {w//2} x {h}")
    else:
        print(f"\n>> 这是普通单目摄像头")

    # 保存原生分辨率的图片
    cv2.imwrite('native_resolution_full.jpg', frame)
    print(f"\n>> 原生分辨率图片已保存: native_resolution_full.jpg")

    # 如果是并排双目，也保存切分后的
    if aspect_ratio > 2.0:
        left = frame[0:h, 0:w//2]
        right = frame[0:h, w//2:w]
        cv2.imwrite('native_resolution_left.jpg', left)
        cv2.imwrite('native_resolution_right.jpg', right)
        print(f">> 左眼图片: native_resolution_left.jpg ({w//2}x{h})")
        print(f">> 右眼图片: native_resolution_right.jpg ({w//2}x{h})")

    # 尝试测试更高分辨率
    print(f"\n" + "=" * 60)
    print("测试摄像头支持的其他分辨率...")
    print("=" * 60)

    # 常见分辨率列表（双目摄像头通常是并排的）
    test_resolutions = [
        (320, 240),   # QVGA
        (640, 240),   # 双目 QVGA
        (640, 480),   # VGA
        (1280, 480),  # 双目 VGA
        (800, 600),   # SVGA
        (1600, 600),  # 双目 SVGA
        (1024, 768),  # XGA
        (2048, 768),  # 双目 XGA
        (1280, 720),  # HD 720p
        (2560, 720),  # 双目 HD 720p
        (1920, 1080), # Full HD 1080p
        (3840, 1080), # 双目 Full HD
    ]

    supported = []
    for width, height in test_resolutions:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if actual_width == width and actual_height == height:
            supported.append((width, height))
            print(f"   支持: {width} x {height}")

    if supported:
        print(f"\n>> 摄像头支持的分辨率:")
        for w, h in supported:
            print(f"   - {w} x {h}")

        # 找到最高分辨率
        max_res = max(supported, key=lambda x: x[0] * x[1])
        print(f"\n>> 最高分辨率: {max_res[0]} x {max_res[1]}")

        # 使用最高分辨率抓取一帧
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, max_res[0])
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, max_res[1])
        ret, frame = cap.read()
        if ret:
            cv2.imwrite('max_resolution_full.jpg', frame)
            print(f">> 最高分辨率图片已保存: max_resolution_full.jpg")

            # 如果是双目，也切分保存
            h, w = frame.shape[:2]
            if w / h > 2.0:
                left = frame[0:h, 0:w//2]
                right = frame[0:h, w//2:w]
                cv2.imwrite('max_resolution_left.jpg', left)
                cv2.imwrite('max_resolution_right.jpg', right)
                print(f"   左眼: max_resolution_left.jpg ({w//2}x{h})")
                print(f"   右眼: max_resolution_right.jpg ({w//2}x{h})")
    else:
        print("   未找到支持的标准分辨率")

    cap.release()

    print("\n" + "=" * 60)
    print("检测完成！请查看生成的图片文件。")
    print("=" * 60)

    return {
        'native_width': w,
        'native_height': h,
        'supported_resolutions': supported,
        'max_resolution': max_res if supported else (w, h)
    }

if __name__ == '__main__':
    result = detect_native_resolution(0)
