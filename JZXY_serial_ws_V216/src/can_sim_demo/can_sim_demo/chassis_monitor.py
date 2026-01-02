import can
import struct
import time

# --- 解析函数定义 ---

def parse_vcu_fb1(data):
    """解析 VCU_FB1 (0x701) 报文: 车辆运动状态反馈"""
    # 协议: 大端序 (Motorola)
    
    # VCU_Vehicle_Spd_APS (车速): 2字节, 无符号, 偏移量 32000, 精度 1
    # 物理值 = (原始值 - 32000) * 1
    raw_speed = struct.unpack('>H', data[0:2])[0]
    speed = raw_speed - 32000
    
    # VCU_TurninAngle_APS (转向角度): 2字节, 无符号, 偏移量 400, 精度 1
    # 物理值 = (原始值 - 400) * 1
    raw_angle = struct.unpack('>H', data[2:4])[0]
    angle = raw_angle - 400
    
    # VCU_Brake_APS (刹车): 1字节, 无符号
    brake = data[4]
    
    # VCU_Park_APS (驻车): 1比特, 位于第5字节的第0位
    park_status = "释放" if (data[5] & 0x01) else "驻车"
    
    return f"速度={speed}rpm, 角度={angle}deg, 刹车={brake}%, 驻车={park_status}"

def parse_vcu_fb2(data):
    """解析 VCU_FB2 (0x702) 报文: 车辆辅助状态反馈"""
    
    # VCU_Pilo_Model_APS (驾驶模式): 1比特, 位于第0字节的第0位
    pilo_model = "自动" if (data[0] & 0x01) else "遥控"
    
    # VCU_HeadLamp_APS (大灯): 1比特, 位于第0字节的第1位
    head_lamp = "开" if (data[0] & 0x02) else "关"
    
    # VCU_Stop_APS (急停状态): 1比特, 位于第1字节的第7位
    stop_status = "触发" if (data[1] & 0x80) else "未触发"
    
    return f"驾驶模式={pilo_model}, 大灯={head_lamp}, 急停状态={stop_status}"

def parse_vcu_fb3(data):
    """解析 VCU_FB3 (0x703) 报文: 车辆电气系统反馈"""
    # 协议: 大端序 (Motorola)
    
    # VCU_VolBat_APS (电池电压): 2字节, 无符号, 精度 0.1
    # 物理值 = 原始值 * 0.1
    raw_voltage = struct.unpack('>H', data[0:2])[0]
    voltage = raw_voltage * 0.1
    
    # VCU_CurBat_APS (电池电流): 2字节, 无符号, 精度 0.1
    # 物理值 = 原始值 * 0.1
    raw_current = struct.unpack('>H', data[2:4])[0]
    current = raw_current * 0.1
    
    # VCU_SOC_APS (剩余电量): 1字节, 无符号
    soc = data[4]
    
    return f"电压={voltage:.1f}V, 电流={current:.1f}A, 电量={soc}%"

# --- 主监听循环 ---

def chassis_monitor(channel='can0'):
    """
    主函数，监听并解析来自底盘的CAN报文。
    """
    print(f"正在启动底盘监视器，监听通道: {channel}...")
    print("按 Ctrl+C 停止。")
    bus = None
    
    # 使用一个字典来存储最新的状态，避免信息刷屏
    latest_status = {
        "0x701": "等待中...",
        "0x702": "等待中...",
        "0x703": "等待中...",
    }

    try:
        bus = can.interface.Bus(channel=channel, interface='socketcan')
        
        while True:
            message = bus.recv(timeout=0.1) # 使用超时，以便能周期性打印
            
            if message is not None:
                # 根据报文ID调用对应的解析函数
                if message.arbitration_id == 0x701:
                    latest_status["0x701"] = parse_vcu_fb1(message.data)
                elif message.arbitration_id == 0x702:
                    latest_status["0x702"] = parse_vcu_fb2(message.data)
                elif message.arbitration_id == 0x703:
                    latest_status["0x703"] = parse_vcu_fb3(message.data)
            
            # 清空屏幕并打印最新状态
            print("\033[H\033[J", end="") # 清屏 (适用于Linux/macOS)
            print("--- 底盘状态实时监控 ---")
            print(f"运动状态 (0x701): {latest_status['0x701']}")
            print(f"辅助状态 (0x702): {latest_status['0x702']}")
            print(f"电气状态 (0x703): {latest_status['0x703']}")
            print("\n(按 Ctrl+C 停止)")
            
            time.sleep(0.2) # 每0.2秒刷新一次屏幕

    except can.CanError as e:
        print(f"\n--- CAN错误 ---")
        print(f"操作出现错误: {e}")
        print("请检查：")
        print(f"  1. CAN接口 '{channel}' 是否存在并已启动。")
        print("  2. 波特率是否与总线上的其他设备匹配。")

    except KeyboardInterrupt:
        print("\n监视器被用户停止。")

    finally:
        if bus:
            bus.shutdown()
            print("CAN总线已关闭。")

if __name__ == '__main__':
    # 在运行此脚本前，请务必确认并设置了正确的波特率！
    # 例如: sudo ip link set can0 up type can bitrate 250000
    chassis_monitor(channel='can0')