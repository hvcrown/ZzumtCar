#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CAN通信测试工具

这个脚本专门用于测试与车辆底盘的CAN通信连接，不包含复杂的控制功能。
它会：
1. 初始化CAN接口
2. 发送必要的心跳消息(0x582)
3. 监听并显示接收到的CAN消息
4. 提供清晰的连接状态反馈
"""

import can
import time
import platform
import argparse
from datetime import datetime

# 常量定义
CAN_ID_HEARTBEAT = 0x582  # 心跳消息ID
TEST_DURATION = 10  # 默认测试时长(秒)
HEARTBEAT_INTERVAL = 0.05  # 心跳发送间隔(50ms)

# 根据操作系统选择默认CAN接口类型
DEFAULT_CAN_INTERFACE = 'usb2can' if platform.system() == 'Windows' else 'socketcan'
DEFAULT_CAN_CHANNEL = 'can0'

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='CAN通信连接测试工具')
    parser.add_argument('--channel', '-c', type=str, default=DEFAULT_CAN_CHANNEL, 
                        help=f'CAN通道名称 (默认: {DEFAULT_CAN_CHANNEL})')
    parser.add_argument('--interface', '-i', type=str, default=DEFAULT_CAN_INTERFACE, 
                        help=f'CAN接口类型 (默认: {DEFAULT_CAN_INTERFACE})')
    parser.add_argument('--duration', '-d', type=int, default=TEST_DURATION, 
                        help=f'测试持续时间(秒) (默认: {TEST_DURATION}s)')
    parser.add_argument('--bitrate', type=int, default=500000, 
                        help='CAN总线波特率 (默认: 500000)')
    return parser.parse_args()

def create_heartbeat_message():
    """创建心跳消息(0x582)"""
    data = bytearray(8)  # 初始化为全0
    # 设置网络使能信号 - 这是最重要的心跳信号
    data[1] |= (1 << 0)  # Byte 1, Bit 0 置 1
    return can.Message(arbitration_id=CAN_ID_HEARTBEAT, data=data, is_extended_id=False)

def init_can_bus(channel, interface, bitrate):
    """初始化CAN总线连接"""
    print(f"[{get_timestamp()}] 正在初始化CAN总线...")
    print(f"  通道: {channel}")
    print(f"  接口: {interface}")
    print(f"  波特率: {bitrate}")
    print(f"  操作系统: {platform.system()}")
    
    try:
        # 根据接口类型配置参数
        if interface == 'socketcan':
            # Linux环境下的socketcan配置优化
            bus = can.interface.Bus(channel=channel, interface=interface, bitrate=bitrate)
            # 检测CAN接口状态
            import subprocess
            try:
                # 检查接口是否存在
                subprocess.run(['ip', 'link', 'show', channel], check=True, capture_output=True)
                print(f"  ✅ CAN接口 '{channel}' 存在")
                # 检查接口是否处于UP状态
                result = subprocess.run(['ip', 'link', 'show', channel], capture_output=True, text=True)
                if 'UP' in result.stdout:
                    print(f"  ✅ CAN接口 '{channel}' 状态: UP")
                else:
                    print(f"  ⚠️ CAN接口 '{channel}' 状态: DOWN - 请执行 'sudo ip link set {channel} up'")
            except Exception as check_e:
                print(f"  ⚠️ 接口状态检查失败: {check_e}")
        else:
            # 对于其他接口类型(如usb2can等)
            bus = can.interface.Bus(channel=channel, interface=interface, bitrate=bitrate)
        
        print(f"[{get_timestamp()}] ✅ CAN总线初始化成功!")
        return bus
    except Exception as e:
        print(f"[{get_timestamp()}] ❌ CAN总线初始化失败!")
        print(f"  错误信息: {str(e)}")
        print("  请检查:")
        
        if platform.system() == 'Windows':
            print(f"  1. CAN设备驱动是否正确安装")
            print(f"  2. 尝试使用其他接口类型，如: python test.py --interface=usb2can")
            print(f"  3. 检查CAN通道名称是否正确")
        else:
            # Linux环境下的详细错误提示
            print(f"  1. CAN接口 '{channel}' 是否已启动: sudo ip link set {channel} up")
            print(f"  2. 波特率设置是否正确: sudo ip link set {channel} type can bitrate {bitrate}")
            print(f"  3. 当前用户是否在'can'用户组: sudo usermod -a -G can $USER")
            print(f"  4. 检查CAN设备连接: ip link show")
            print(f"  5. 常见修复命令:")
            print(f"     - 重新配置CAN接口: sudo ip link set {channel} type can bitrate {bitrate}")
            print(f"     - 启动CAN接口: sudo ip link set {channel} up")
            print(f"     - 检查CAN统计: ip -s -d link show {channel}")
        
        return None

def get_timestamp():
    """获取当前时间戳"""
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def message_receiver(bus, stop_event):
    """CAN消息接收线程函数"""
    print(f"[{get_timestamp()}] 📡 开始监听CAN消息...")
    print(f"[{get_timestamp()}] 📊 接收状态: 等待消息中...")
    
    received_messages = {}
    connection_status = {
        'last_received_time': time.time(),
        'connection_ok': True,
        'last_warning_time': 0,
        'error_count': 0,
        'total_received': 0
    }
    
    # 记录特定类型消息
    specific_messages = {
        'response_count': 0,
        'error_messages': 0,
        'unknown_messages': 0
    }
    
    while not stop_event.is_set():
        try:
            message = bus.recv(timeout=0.1)
            if message:
                connection_status['total_received'] += 1
                connection_status['last_received_time'] = time.time()
                connection_status['connection_ok'] = True
                
                # 记录消息ID出现次数
                msg_id = message.arbitration_id
                received_messages[msg_id] = received_messages.get(msg_id, 0) + 1
                
                # 分类消息
                if msg_id != CAN_ID_HEARTBEAT:
                    specific_messages['response_count'] += 1
                    indicator = "📥 ✅ 接收: ID=0x{:03X} (回复消息)".format(msg_id)
                else:
                    indicator = "📥 ↙️ 接收: ID=0x{:03X}".format(msg_id)
                
                print(f"[{get_timestamp()}] {indicator}, DLC={message.dlc}, "
                      f"Data={['0x{:02X}'.format(byte) for byte in message.data]}")
            
            # 定期检查连接状态（每秒更新一次）
            current_time = time.time()
            if current_time - connection_status['last_received_time'] > 1.0:
                # 连接超时检测
                if current_time - connection_status['last_received_time'] > 3.0 and current_time - connection_status['last_warning_time'] > 2.0:
                    if connection_status['connection_ok']:
                        print(f"[{get_timestamp()}] ⚠️  连接状态: 警告 - 3秒内未收到任何消息")
                        connection_status['connection_ok'] = False
                        connection_status['last_warning_time'] = current_time
                
                # 定期显示连接状态
                if connection_status['total_received'] > 0:
                    status = "✅ 正常" if connection_status['connection_ok'] else "⚠️  不稳定"
                    print(f"[{get_timestamp()}] 📊 连接状态: {status} | 已接收: {connection_status['total_received']} 帧")
        except can.CanError as e:
            connection_status['error_count'] += 1
            specific_messages['error_messages'] += 1
            print(f"[{get_timestamp()}] ❌ 接收错误: {e}")
            # 在Linux下，可能是设备断开连接
            if platform.system() != 'Windows':
                print(f"  💡 诊断提示: 检查CAN设备是否断开连接")
                print(f"  💡 解决命令: sudo ip link set {bus.channel} down && sudo ip link set {bus.channel} up")
        except Exception as e:
            if not stop_event.is_set():
                print(f"[{get_timestamp()}] ⚠️  接收线程异常: {e}")
    
    # 详细的连接质量分析报告
    print(f"\n[{get_timestamp()}] 📋 连接质量分析报告")
    print("=" * 60)
    
    # 基础统计
    print(f"📊 接收统计:")
    if not received_messages:
        print("  ❌ 未收到任何CAN消息 - 可能存在连接问题")
        print("  💡 检查: CAN接口配置、波特率、设备连接")
    else:
        print(f"  ✅ 收到消息总数: {connection_status['total_received']} 帧")
        print(f"  📋 不同消息类型: {len(received_messages)} 种")
        print(f"  ❌ 错误次数: {connection_status['error_count']}")
    
    # 消息详情
    print(f"\n📋 消息详情:")
    for msg_id, count in sorted(received_messages.items()):
        type_str = "(心跳消息)" if msg_id == CAN_ID_HEARTBEAT else "(回复消息)" if specific_messages['response_count'] > 0 else "(未知消息)"
        print(f"  ID=0x{msg_id:03X}: {count}次 {type_str}")
    
    # 通信质量评估
    print(f"\n📋 通信质量评估:")
    if not received_messages:
        print("  ❌ 连接状态: 失败 - 无法建立通信")
    elif specific_messages['response_count'] > 0:
        print("  ✅ 连接状态: 良好 - 成功建立双向通信")
        print("  📊 通信类型: 双向通信 (发送和接收均正常)")
    else:
        print("  ⚠️  连接状态: 单向通信 - 只发送未收到回复")
        print("  💡 可能原因: 设备未响应、网络问题、配置错误")
    
    # 错误率分析
    if connection_status['error_count'] > 0:
        error_rate = (connection_status['error_count'] / (connection_status['total_received'] + connection_status['error_count'])) * 100
        print(f"  ⚠️  错误率: {error_rate:.1f}%")
        if error_rate > 10:
            print("  💡 警告: 错误率较高，检查物理连接和信号质量")
    
    print("=" * 60)
    
    print(f"[{get_timestamp()}] 📊 消息统计:")
    for msg_id, count in sorted(received_messages.items()):
        print(f"  ID=0x{msg_id:03X}: {count}次")

def main():
    """主函数"""
    args = parse_arguments()
    
    print("=" * 60)
    print("         CAN通信连接测试工具")
    print("=" * 60)
    print("此工具仅用于测试与车辆底盘的CAN通信连接")
    print(f"测试将持续 {args.duration} 秒...")
    print(f"按 Ctrl+C 随时停止测试")
    print("=" * 60)
    print("📊 连接状态反馈说明:")
    print("✅ - 通信正常")
    print("⚠️ - 警告或不稳定")
    print("❌ - 错误或连接失败")
    print("📤 - 发送状态")
    print("📥 - 接收状态")
    print("=" * 60)
    
    # Linux环境下的自动检测和提示
    if platform.system() != 'Windows':
        print(f"[{get_timestamp()}] 🔍 Linux环境检测:")
        print(f"  推荐命令:")
        print(f"  - 查看CAN接口: ip link show | grep can")
        print(f"  - 配置CAN接口: sudo ip link set {args.channel} type can bitrate {args.bitrate}")
        print(f"  - 启动CAN接口: sudo ip link set {args.channel} up")
        print(f"  - 检查接口状态: ip -s -d link show {args.channel}")
        print("=" * 60)
    
    # 初始化CAN总线
    bus = init_can_bus(args.channel, args.interface, args.bitrate)
    if not bus:
        print("测试终止，无法初始化CAN总线。")
        return
    
    # 创建心跳消息
    heartbeat_msg = create_heartbeat_message()
    
    # 导入线程和事件模块
    import threading
    stop_event = threading.Event()
    
    # 启动消息接收线程
    receiver_thread = threading.Thread(target=message_receiver, args=(bus, stop_event))
    receiver_thread.daemon = True
    receiver_thread.start()
    
    try:
        # 发送心跳消息并计时
        start_time = time.time()
        end_time = start_time + args.duration
        heartbeat_count = 0
        success_count = 0
        error_count = 0
        last_status_time = start_time
        
        print(f"[{get_timestamp()}] 📤 开始发送心跳消息(0x582)...")
        print(f"[{get_timestamp()}] 📊 实时状态更新将每秒显示")
        
        while time.time() < end_time:
            try:
                bus.send(heartbeat_msg)
                success_count += 1
                
                # 实时显示发送状态（每秒更新一次）
                current_time = time.time()
                if current_time - last_status_time >= 1.0:
                    progress = (current_time - start_time) / (end_time - start_time)
                    send_rate = success_count / (current_time - start_time + 0.001)
                    status = "✅" if error_count == 0 else "⚠️" if error_count < 5 else "❌"
                    
                    print(f"[{get_timestamp()}] 📤 {status} 心跳发送中: 已发送{heartbeat_count}个 | 速率: {send_rate:.1f} 帧/秒 | 错误: {error_count}")
                    last_status_time = current_time
                    
                    # 显示进度条
                    bar_length = 30
                    filled_length = int(bar_length * progress)
                    bar = '█' * filled_length + '-' * (bar_length - filled_length)
                    print(f'[{get_timestamp()}] 📊 进度: |{bar}| {int(progress * 100)}%', end='\r')
            except can.CanError as e:
                error_count += 1
                # 错误率过高时才显示详细错误
                if error_count % 5 == 1 or error_count > 10:
                    print(f"[{get_timestamp()}] ❌ 心跳发送失败: {e}")
                    if platform.system() != 'Windows':
                        print(f"  💡 快速修复: sudo ip link set {args.channel} down && sudo ip link set {args.channel} up")
            except Exception as e:
                print(f"[{get_timestamp()}] ⚠️  发送异常: {e}")
            
            heartbeat_count += 1
            time.sleep(HEARTBEAT_INTERVAL)
            
        print()  # 换行，避免进度条覆盖
        
        # 停止接收线程
        stop_event.set()
        receiver_thread.join(timeout=1.0)
        
        # 实时发送状态更新器
        def print_progress_bar(progress):
            bar_length = 30
            filled_length = int(bar_length * progress)
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            print(f'[{get_timestamp()}] 📊 进度: |{bar}| {int(progress * 100)}%', end='\r')
        
        # 显示测试结果
        print("\n" + "=" * 60)
        print(f"[{get_timestamp()}] 📋 测试完成!")
        print("=" * 60)
        print(f"📊 发送统计:")
        print(f"  总时长: {args.duration}秒")
        print(f"  发送心跳数: {heartbeat_count}")
        print(f"  成功发送: {success_count}")
        print(f"  失败次数: {heartbeat_count - success_count}")
        print(f"  发送成功率: {success_count/heartbeat_count*100:.1f}%")
        
        # 详细的发送质量评估
        print(f"\n📊 发送质量评估:")
        send_success_rate = success_count/heartbeat_count
        if send_success_rate == 0:
            print("  ❌ 发送状态: 失败 - 无法发送任何消息")
            print("  💡 检查: 接口权限、设备连接、硬件故障")
        elif send_success_rate < 0.7:
            print("  ❌ 发送状态: 严重问题 - 发送成功率过低")
            print("  💡 检查: CAN总线负载、硬件故障、信号干扰")
        elif send_success_rate < 0.9:
            print("  ⚠️  发送状态: 不稳定 - 存在较多发送失败")
            print("  💡 检查: 网络稳定性、波特率配置")
        else:
            print("  ✅ 发送状态: 良好 - 消息发送正常")
        
        # 综合通信评估
        print(f"\n📊 综合通信评估:")
        if send_success_rate < 0.7:
            print("  ❌ 通信总体状态: 失败 - 请优先解决发送问题")
        else:
            print("  ✅ 通信总体状态: 发送功能正常")
            print("  📋 查看上方接收分析报告获取完整通信状态")
        
        print("=" * 60)
        print("💡 使用提示:")
        print("1. 确保CAN接口配置正确: bitrate, up状态")
        print("2. 检查物理连接和终端电阻")
        print("3. 双向通信是正常工作的必要条件")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print(f"\n[{get_timestamp()}] ⏹️  用户中断测试")
        stop_event.set()
        receiver_thread.join(timeout=1.0)
    except Exception as e:
        print(f"\n[{get_timestamp()}] ❌ 测试过程中发生错误: {e}")
    finally:
        if bus:
            print(f"[{get_timestamp()}] 🔌 关闭CAN总线连接")
            bus.shutdown()

if __name__ == '__main__':
    main()