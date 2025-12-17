"""测试摄像头模式启动"""
import os
os.environ['STREAM_MODE'] = 'camera'

print("1. 开始导入模块...")
try:
    from config import config
    print(f"2. 配置加载成功，模式: {config.STREAM_MODE.value}")
except Exception as e:
    print(f"配置加载失败: {e}")
    exit(1)

print("3. 测试摄像头模块导入...")
try:
    from camera_capture import CameraManager
    print("4. 摄像头模块导入成功")
except Exception as e:
    print(f"摄像头模块导入失败: {e}")
    exit(1)

print("5. 测试摄像头初始化...")
try:
    manager = CameraManager(left_index=0, right_index=0, width=640, height=480, jpeg_quality=80)
    print("6. 摄像头管理器创建成功")

    left_ok, right_ok = manager.start()
    print(f"7. 摄像头启动结果 - 左眼: {left_ok}, 右眼: {right_ok}")

    if left_ok or right_ok:
        print("8. 测试获取帧...")
        import time
        time.sleep(1)  # 等待摄像头初始化
        frame = manager.get_left_frame()
        if frame:
            print(f"9. 成功获取帧，大小: {len(frame)} 字节")
        else:
            print("9. 获取帧失败（返回 None）")

    manager.stop()
    print("10. 测试完成，摄像头已关闭")

except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
