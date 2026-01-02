import os
import time

def send_can_messages():
    """
    Sends two CAN messages every 50ms.

    For CAN ID `0x581`, the first two bytes (16-bit value) start at `0x0000`
    and increase by `0x10` every 50ms until `0xFFFF` is reached.
    The rest of the 8-byte payload remains zero. Also sends the existing
    `0x582` message unchanged.
    """
    counter = 0x0000
    step = 0x100
    max_val = 0xFFFF

    can_id_2_payload = "582#0100000000000000"

    try:
        while counter <= max_val:
            # first two bytes as 4 hex chars, pad rest to 16 hex chars (8 bytes)
            first_two = f"{counter:04X}"
            payload_581 = f"{first_two}000000000000"
            can_command_1 = f"cansend can0 581#{payload_581}"

            os.system(can_command_1)
            os.system(f"cansend can0 {can_id_2_payload}")

            time.sleep(0.05)
            counter += step

        print("Reached 0xFFFF, stopping CAN sender.")
    except KeyboardInterrupt:
        print("Interrupted by user — stopping CAN sender.")


if __name__ == '__main__':
    send_can_messages()