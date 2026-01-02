import can
import time
import os

def send_heartbeat():
    """Sends remote controller heartbeat messages on the CAN bus."""
    
    # Check if the user is root
    if os.geteuid() != 0:
        print("This script requires root privileges to access the CAN interface.")
        print("Please run with sudo.")
        return

    # Bring can0 interface up
    try:
        os.system('ip link set can0 down')
        os.system('ip link set can0 type can bitrate 500000')
        os.system('ifconfig can0 txqueuelen 1000')
        os.system('ip link set can0 up')
        print("Successfully set can0 bitrate to 500000 and brought it up.")
    except Exception as e:
        print(f"Error setting up can0 interface: {e}")
        return

    try:
        # Set up the CAN bus
        bus = can.interface.Bus(channel='can0', interface='socketcan')
        print("CAN bus is up.")
    except Exception as e:
        print(f"Error setting up CAN bus: {e}")
        print("Please make sure the CAN interface is configured correctly.")
        return

    # Create the two heartbeat messages
    msg1 = can.Message(
        arbitration_id=0x581,
        data=[0xA0, 0x20, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        is_extended_id=False
    )
    msg2 = can.Message(
        arbitration_id=0x582,
        data=[0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        is_extended_id=True
    )
    msg0 = can.Message(
        arbitration_id = 0x582,
        data=[0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        is_extended_id = False
    )

    print("Sending heartbeat messages with IDs 0x18ef1101 and 0x18ef1102 every 20ms...")
    print("Press Ctrl+C to stop.")
    try:
        bus.send(msg0)
        bus.send(msg1)
        bus.send(msg2)
    except can.CanError as e:
        print(f"Failed to send message: {e}")
        
        time.sleep(0.02)  # 20ms
    finally:
        bus.shutdown()
        print("CAN bus is down.")

if __name__ == "__main__":
    send_heartbeat()
