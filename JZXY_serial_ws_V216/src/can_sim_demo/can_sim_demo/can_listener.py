import can
import struct
import time

# --- 解析函数定义 (包含最终修正) ---

def parse_vcu_fb1(data):
    """解析 VCU_FB1 (0x701) 报文: 车辆运动状态反馈"""
    # 协议: 小端序 (Intel)
    try:
        # VCU_Vehicle_Spd_APS (车速): 2字节, 无符号, 偏移量 32000, 精度 1
        raw_speed = struct.unpack('<H', data[0:2])[0]
        speed = raw_speed - 32000
        
        # VCU_TurninAngle_APS (转向角度): 2字节, 无符号, 偏移量 400, 精度 1
        raw_angle = struct.unpack('<H', data[2:4])[0]
        angle = raw_angle - 400
        
        # VCU_Brake_APS (刹车): 1字节, 无符号
        brake = data[4]
        
        # VCU_Park_APS (驻车): 1比特, 位于第5字节的第0位
        park_status = "释放" if (data[5] & 0x01) else "驻车"
        
        return f"速度={speed}rpm, 角度={angle}deg, 刹车={brake}%, 驻车={park_status}"
    except (struct.error, IndexError):
        return "数据长度不足或格式错误"

def parse_vcu_fb2(data):
    """解析 VCU_FB2 (0x702) 报文: 车辆辅助状态反馈"""
    try:
        # VCU_Pilo_Model_APS (驾驶模式): 1比特, 位于第0字节的第0位
        pilo_model = "自动" if (data[0] & 0x01) else "遥控"
        
        # VCU_HeadLamp_APS (大灯): 1比特, 位于第0字节的第1位
        head_lamp = "开" if (data[0] & 0x02) else "关"
        
        # VCU_Stop_APS (急停状态): 1比特, 位于第1字节的第7位
        stop_status = "触发" if (data[1] & 0x80) else "未触发"
        
        return f"驾驶模式={pilo_model}, 大灯={head_lamp}, 急停状态={stop_status}"
    except IndexError:
        return "数据长度不足"

def parse_vcu_fb3(data):
    """解析 VCU_FB3 (0x703) 报文: 车辆电气系统反馈 (最终修正版)"""
    # 协议: 小端序 (Intel)
    try:
        # VCU_VolBat_APS (电池电压): 2字节, 无符号, 精度 0.1, 偏移量 0
        raw_voltage = struct.unpack('<H', data[0:2])[0]
        voltage = raw_voltage * 0.1
        
        # VCU_CurBat_APS (电池电流): 2字节, 无符号, 精度 0.1, 偏移量 32000
        raw_current = struct.unpack('<H', data[2:4])[0]
        current = (raw_current - 32000) * 0.1
        
        # VCU_SOC_APS (剩余电量): 2字节, 无符号, 精度 1, 偏移量 0
        soc = struct.unpack('<H', data[4:6])[0]
        
        return f"电压={voltage:.1f}V, 电流={current:.1f}A, 电量={soc}%"
    except (struct.error, IndexError):
        return "数据长度不足或格式错误"

# --- 主监听循环 ---

def can_parser_logger(channel='can0'):
    """
    主函数，实时监听、解析并以日志形式打印来自底盘的CAN报文。
    """
    print(f"启动实时日志记录器，监听通道: {channel}...")
    print("按 Ctrl+C 停止。")
    bus = None
    
    # 创建一个解析函数字典，方便调用
    parsers = {
        0x701: parse_vcu_fb1,
        0x702: parse_vcu_fb2,
        0x703: parse_vcu_fb3,
    }

    try:
        bus = can.interface.Bus(channel=channel, interface='socketcan')
        
        while True:
            message = bus.recv() # 阻塞直到收到一条消息
            
            if message is not None:
                parser = parsers.get(message.arbitration_id)
                if parser:
                    # 如果是已知的反馈报文ID，则调用解析函数
                    parsed_data = parser(message.data)
                    hex_data = message.data.hex(' ').upper()
                    print(f"[{message.timestamp:.6f}] ID: {message.arbitration_id:03X} | {parsed_data} | Data: {hex_data}")
                else:
                    # 如果是未知的报文ID，则打印原始信息
                    hex_data = message.data.hex(' ').upper()
                    print(f"[{message.timestamp:.6f}] ID: {message.arbitration_id:03X} | 未知报文 | DL: {message.dlc} | Data: {hex_data}")

    except can.CanError as e:
        print(f"\n--- CAN错误 ---")
        print(f"操作出现错误: {e}")
        print("请检查：")
        print(f"  1. CAN接口 '{channel}' 是否存在并已启动。")
        print(f"  2. 波特率是否与总线上的其他设备匹配。")

    except KeyboardInterrupt:
        print("\n日志记录器被用户停止。")

    finally:
        if bus:
            bus.shutdown()
            print("CAN总线已关闭。")

if __name__ == '__main__':
    # 在运行此脚本前，请务必确认并设置了正确的波特率！
    # 例如: sudo ip link set can0 up type can bitrate 250000
    can_parser_logger(channel='can0')