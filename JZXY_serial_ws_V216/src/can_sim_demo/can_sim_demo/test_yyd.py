import can
import time
from datetime import datetime

# 配置CAN接口（适配边缘计算盒子的板载CAN）
bus = can.interface.Bus(
    interface='socketcan',
    channel='can0',
    bitrate=500000  # 与底盘波特率一致
)

# 核心参数（按底盘要求）
HEARTBEAT_IDS = [0x18ef1101, 0x18ef1102]  # 扩展帧心跳ID
SEND_PERIOD = 0.02  # 发送周期20ms（匹配底盘监听周期）
DATA_LENGTH = 8     # 数据帧大小8字节
DATA = [0x00] * DATA_LENGTH  # 8字节数据

# 底盘相关的反馈报文ID（从协议和实际通信中确认）
CHASSIS_FEEDBACK_IDS = [0x702, 0x703, 0x121, 0x700]  # 仅关注这些ID的反馈

def print_feedback(msg):
    """仅打印底盘特定ID的反馈报文，忽略无关报文"""
    # 过滤非底盘ID的报文
    if msg.arbitration_id not in CHASSIS_FEEDBACK_IDS:
        return
    
    # 解析并打印有效反馈
    frame_type = "扩展帧" if msg.is_extended_id else "标准帧"
    print(f"\n【底盘反馈】")
    print(f"  ID: 0x{msg.arbitration_id:X} ({frame_type})")
    print(f"  数据长度: {msg.dlc} 字节")
    print(f"  数据内容: {[hex(b) for b in msg.data]}")
    print(f"  时间戳: {msg.timestamp:.6f}秒")

try:
    print(f"开始发送心跳（周期{int(SEND_PERIOD*1000)}ms）...（按Ctrl+C停止）")
    last_send_time = datetime.now()
    
    while True:
        # 按20ms周期发送心跳报文
        current_time = datetime.now()
        elapsed = (current_time - last_send_time).total_seconds()
        
        if elapsed >= SEND_PERIOD:
            for can_id in HEARTBEAT_IDS:
                msg = can.Message(
                    arbitration_id=can_id,
                    data=DATA,
                    is_extended_id=True,
                    dlc=DATA_LENGTH
                )
                try:
                    bus.send(msg, timeout=0.005)
                    print(f"发送成功：ID=0x{can_id:X}, 8字节数据", end='\r')
                except can.CanError as e:
                    print(f"发送失败（ID=0x{can_id:X}）：{e}")
            
            last_send_time = current_time
        
        # 监听底盘反馈（仅处理特定ID）
        feedback = bus.recv(0.001)
        if feedback:
            print_feedback(feedback)
        
        # 微调等待时间，平衡实时性和CPU占用
        time.sleep(0.001)

except KeyboardInterrupt:
    print("\n用户终止，停止发送和监听")
finally:
    bus.shutdown()
    print("CAN总线已关闭")