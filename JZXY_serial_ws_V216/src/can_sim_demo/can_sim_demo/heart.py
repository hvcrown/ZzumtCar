import can
import time

def wait_for_other_node(bus):
    """
    等待其他节点上线的信号
    """
    print("正在等待其他节点上线...")
    # TODO: 在这里定义你要监听的特定CAN ID
    # 例如，假设另一个节点上线后会发送ID为 0x700 的消息
    target_node_id = 0x700 
    
    while True:
        msg = bus.recv() # 阻塞等待消息
        if msg is not None and msg.arbitration_id == target_node_id:
            print(f"检测到节点 (ID: {hex(target_node_id)}) 上线。")
            break

def main():
    # 配置 CAN 接口，假设使用的是 socketcan 和 can0
    # 注意：运行前请确保 can0 已启动并配置好波特率 500k
    # sudo ip link set can0 up type can bitrate 500000
    try:
        # 'bustype' 已弃用，改用 'interface'
        bus = can.interface.Bus(channel='can0', interface='socketcan')
    except OSError:
        print("错误: 无法打开 can0 接口。请确保接口已启动。")
        return

    # 等待其他节点上线
    wait_for_other_node(bus)

    print("开始发送遥控器心跳包...")
    print("ID: 18ef1101, 18ef1102 (扩展帧)")
    print("内容: 全0")
    print("周期: 20ms")

    try:
        while True:
            # 构建消息 1: 18ef1101
            msg1 = can.Message(
                arbitration_id=0x18ef1101,
                is_extended_id=True,
                data=[0x00]
            )
            # 构建消息 2: 18ef1102
            msg2 = can.Message(
                arbitration_id=0x18ef1102,
                is_extended_id=True,
                data=[0x00]
            )

            # 发送消息
            bus.send(msg1)
            bus.send(msg2)

            # 延时，保持总周期约为 20ms
            time.sleep(0.020)

    except KeyboardInterrupt:
        print("\n停止发送")
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        if 'bus' in locals():
            bus.shutdown()

if __name__ == "__main__":
    main()
