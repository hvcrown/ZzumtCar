#!/usr/bin/env python3
"""Monitor candump output (stdin) and print parsed info for relevant IDs.

Usage:
  sudo candump can0 | python3 monitor_can.py

It extracts frames with IDs 0x581,0x582,0x701,0x702,0x703 and prints decoded fields.
"""
import sys
import re

INTEREST = {0x581, 0x582, 0x701, 0x702, 0x703}

def hexbytes_from_line(line):
    # find all two-hex-byte groups
    return re.findall(r"\b([0-9A-Fa-f]{2})\b", line)

def id_from_line(line):
    # find first hex-like token that is 3 hex digits or more (ID)
    m = re.search(r"\b([0-9A-Fa-f]{2,8})\b", line)
    if not m:
        return None
    tok = m.group(1)
    try:
        return int(tok, 16)
    except Exception:
        return None

def parse_and_print(line):
    hb = hexbytes_from_line(line)
    if not hb:
        return
    # find ID token specifically (candump format: iface ID [len] bytes)
    parts = line.split()
    # try to locate ID in parts
    frame_id = None
    for p in parts:
        if re.fullmatch(r"[0-9A-Fa-f]{3,8}", p):
            # ensure this isn't the hex data bytes (we pick the first long token)
            # common candump layout: can0  582   [8] 01 00 ... -> ID is second token
            frame_id = int(p, 16)
            break

    if frame_id is None:
        frame_id = id_from_line(line)
    if frame_id is None or frame_id not in INTEREST:
        return

    bytes_list = [int(x,16) for x in hb][:8]
    if frame_id == 0x582 or frame_id == 0x702:
        byte0 = bytes_list[0] if len(bytes_list)>0 else 0
        control_mode = byte0 & 0x01
        headlamp = (byte0 >> 1) & 1
        left_net = (byte0 >> 2) & 1
        left_turn = (byte0 >> 3) & 1
        right_net = (byte0 >> 4) & 1
        right_turn = (byte0 >> 5) & 1
        flash = (byte0 >> 6) & 1
        brake_light = (byte0 >> 7) & 1
        byte1 = bytes_list[1] if len(bytes_list)>1 else 0
        emergency_stop = byte1 & 1
        net_enable = (byte1 >> 1) & 1
        side = 'REQ' if frame_id==0x582 else 'FB'
        print(f"{side} 0x{frame_id:X}: raw={bytes_list} ctrl_mode={control_mode} headlamp={headlamp} left_turn={left_turn} right_turn={right_turn} flash={flash} brake_light={brake_light} emerg={emergency_stop} net_enable={net_enable}")
    elif frame_id == 0x581:
        print(f"REQ 0x581: raw={bytes_list}")
    elif frame_id == 0x701 or frame_id == 0x703:
        print(f"FB  0x{frame_id:X}: raw={bytes_list}")

def main():
    try:
        for line in sys.stdin:
            line = line.strip()
            parse_and_print(line)
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    main()
