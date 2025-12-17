"""
检测摄像头分辨率和格式
"""
import cv2

def check_camera(index=0):
    """检查指定摄像头的分辨率"""
    print(f"\n正在检测摄像头 {index}...")

    cap = cv2.VideoCapture(index)

    if not cap.isOpened():
        print(f"无法打开摄像头 {index}")
        return None

    # 读取一帧
    ret, frame = cap.read()

    if not ret:
        print(f"无法从摄像头 {index} 读取画面")
        cap.release()
        return None

    height, width, channels = frame.shape

    print(f">> 摄像头 {index} 信息:")
    print(f"   分辨率: {width} x {height}")
    print(f"   通道数: {channels}")
    print(f"   像素总数: {width * height}")

    # 判断是否是并排双目
    aspect_ratio = width / height
    print(f"   宽高比: {aspect_ratio:.2f}")

    if aspect_ratio > 2.0:
        print(f"\n>> 检测结果: 这可能是并排双目摄像头！")
        print(f"   建议切分方式:")
        print(f"   - 左眼: [0:{height}, 0:{width//2}]  → {width//2} x {height}")
        print(f"   - 右眼: [0:{height}, {width//2}:{width}]  → {width//2} x {height}")
        result = {
            'width': width,
            'height': height,
            'is_stereo': True,
            'left_crop': (0, 0, width//2, height),
            'right_crop': (width//2, 0, width, height)
        }
    else:
        print(f"\n>> 检测结果: 这是普通单目摄像头")
        result = {
            'width': width,
            'height': height,
            'is_stereo': False
        }

    # 保存测试图片
    cv2.imwrite('camera_test_full.jpg', frame)
    print(f"\n>> 完整画面已保存到: camera_test_full.jpg")

    if result.get('is_stereo'):
        # 切分并保存左右眼
        left_frame = frame[0:height, 0:width//2]
        right_frame = frame[0:height, width//2:width]

        cv2.imwrite('camera_test_left.jpg', left_frame)
        cv2.imwrite('camera_test_right.jpg', right_frame)
        print(f">> 左眼画面已保存到: camera_test_left.jpg")
        print(f">> 右眼画面已保存到: camera_test_right.jpg")

    cap.release()
    return result

if __name__ == '__main__':
    print("=" * 60)
    print("摄像头分辨率检测工具")
    print("=" * 60)

    result = check_camera(0)

    if result:
        print("\n" + "=" * 60)
        print("检测完成！请查看保存的图片文件来确认切分效果。")
        print("=" * 60)
