import os
import time

def send_can_messages():
    """
    Sends two CAN messages every 50ms.
    """
    can_command_1 = "cansend can0 581#D27F990100000000" # 
    can_command_2 = "cansend can0 582#0100000000000000"

    while True:
        os.system(can_command_1)
        os.system(can_command_2)
        time.sleep(0.02)

if __name__ == '__main__':
    try:
        send_can_messages()
    except KeyboardInterrupt:
        print("Stopping CAN message sender.")
