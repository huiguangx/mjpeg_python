"""
测试摄像头实际帧率
"""
import cv2
import time

def test_camera_fps(camera_index=0, width=2560, height=720, duration=3):
    """测试摄像头实际帧率"""
    print(f"正在测试摄像头 {camera_index} 的实际帧率...")
    print(f"目标分辨率: {width}x{height}")
    print(f"测试时长: {duration} 秒\n")

    # 打开摄像头
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print("无法打开摄像头")
        return

    # 设置分辨率
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    time.sleep(0.5)  # 等待稳定

    # 获取实际分辨率
    actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"实际分辨率: {actual_width}x{actual_height}")

    # 尝试获取摄像头报告的帧率
    reported_fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"摄像头报告帧率: {reported_fps} FPS")

    # 实际测试帧率
    print(f"\n开始实际测试 {duration} 秒...")
    frame_count = 0
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("读帧失败")
            break

        frame_count += 1

        elapsed = time.time() - start_time
        if elapsed >= duration:
            break

    end_time = time.time()
    actual_duration = end_time - start_time

    # 计算实际帧率
    actual_fps = frame_count / actual_duration

    print(f"\n测试完成！")
    print(f"=" * 60)
    print(f"测试时长: {actual_duration:.2f} 秒")
    print(f"捕获帧数: {frame_count}")
    print(f"实际帧率: {actual_fps:.2f} FPS")
    print(f"=" * 60)

    # 给出建议
    print(f"\n建议配置:")
    if actual_fps >= 55:
        print(f"  FRAME_INTERVAL = 0.0167  # 60 FPS")
    elif actual_fps >= 45:
        print(f"  FRAME_INTERVAL = 0.020   # 50 FPS")
    elif actual_fps >= 25:
        print(f"  FRAME_INTERVAL = 0.033   # 30 FPS (当前)")
    else:
        print(f"  FRAME_INTERVAL = 0.067   # 15 FPS")

    print(f"\n注意: 配置的帧率不要超过摄像头实际帧率 {actual_fps:.0f} FPS")

    cap.release()

if __name__ == '__main__':
    # 测试高分辨率
    test_camera_fps(0, 2560, 720, duration=3)
