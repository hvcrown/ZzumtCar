#!/usr/bin/env python3
import time
import sys
import threading
import can
import logging

# Try to import the VehicleController from the installed package
try:
    from vehicle_can_interface.jupyter_api import VehicleController
except ImportError:
    print("Error: Could not import vehicle_can_interface. Make sure you have sourced the workspace setup.bash.")
    sys.exit(1)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('APITester')

class CanMonitor:
    def __init__(self, channel='can0', bustype='socketcan'):
        self.channel = channel
        self.bustype = bustype
        self.bus = None
        self.latest_581 = None
        self.latest_582 = None
        self.running = False
        self.thread = None

    def start(self):
        try:
            self.bus = can.interface.Bus(channel=self.channel, bustype=self.bustype)
            self.running = True
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()
            logger.info(f"CAN Monitor started on {self.channel}")
            return True
        except Exception as e:
            logger.warning(f"Could not connect to CAN bus for monitoring: {e}")
            logger.warning("Verification of CAN messages will be skipped.")
            return False

    def _loop(self):
        while self.running:
            try:
                msg = self.bus.recv(timeout=0.1)
                if msg:
                    if msg.arbitration_id == 0x581:
                        self.latest_581 = msg.data
                    elif msg.arbitration_id == 0x582:
                        self.latest_582 = msg.data
            except Exception as e:
                logger.error(f"CAN receive error: {e}")
                time.sleep(1)

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
        if self.bus:
            self.bus.shutdown()

    def get_latest_581(self):
        return self.latest_581

    def get_latest_582(self):
        return self.latest_582

def interactive_control():
    logger.info("Initializing VehicleController (ROS 2)...")
    controller = VehicleController()
    
    # Start CAN Monitor
    monitor = CanMonitor()
    has_monitor = monitor.start()
    
    time.sleep(2) # Wait for connections
    
    print("\n" + "="*50)
    print("Interactive Vehicle Control")
    print("Each command will run for 10 seconds then stop.")
    print("="*50)
    print("Commands:")
    print("  w: Forward (1.0 m/s)")
    print("  s: Backward (-1.0 m/s)")
    print("  a: Left Turn (0.5 rad, 0.5 m/s)")
    print("  d: Right Turn (-0.5 rad, 0.5 m/s)")
    print("  l: Lights Test (Headlamp + Left Turn)")
    print("  b: Brake Test")
    print("  q: Quit")
    print("="*50)

    try:
        while True:
            cmd = input("\nEnter command (w/s/a/d/l/b/q): ").strip().lower()
            
            if cmd == 'q':
                break
            
            action_name = ""
            
            if cmd == 'w':
                action_name = "Forward (1.0 m/s)"
                controller.set_brake(0)
                controller.drive(speed=1.0, steering_angle=0.0)
            elif cmd == 's':
                action_name = "Backward (-1.0 m/s)"
                controller.set_brake(0)
                controller.drive(speed=-1.0, steering_angle=0.0)
            elif cmd == 'a':
                action_name = "Left Turn (0.5 rad)"
                controller.set_brake(0)
                controller.drive(speed=0.5, steering_angle=2)
            elif cmd == 'd':
                action_name = "Right Turn (-0.5 rad)"
                controller.set_brake(0)
                controller.drive(speed=0.5, steering_angle=-2)
            elif cmd == 'l':
                action_name = "Lights (Headlamp + Left Turn)"
                controller.set_lights(headlamp=1, left_turn=1)
            elif cmd == 'b':
                action_name = "Brake (100%)"
                controller.set_brake(100)
            else:
                print("Unknown command.")
                continue
                
            logger.info(f"Executing: {action_name} for 10 seconds...")
            
            # Countdown
            for i in range(10, 0, -1):
                print(f"Time remaining: {i}s...", end='\r', flush=True)
                time.sleep(1)
            print("Time remaining: 0s   ")
            
            logger.info("Stopping...")
            # Reset everything
            controller.stop()
            controller.set_lights(headlamp=0, left_turn=0, right_turn=0, stop_lamp=0)
            
            # Optional: Check monitor
            if has_monitor:
                data581 = monitor.get_latest_581()
                data582 = monitor.get_latest_582()
                if data581:
                    raw_speed = int.from_bytes(data581[0:2], 'little')
                    logger.info(f"Monitor 0x581 Speed Raw: {raw_speed}")
                if data582:
                    logger.info(f"Monitor 0x582 Byte0: 0x{data582[0]:02x}")

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        logger.info("Shutting down...")
        controller.stop()
        monitor.stop()

if __name__ == "__main__":
    interactive_control()
