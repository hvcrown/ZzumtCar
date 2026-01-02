std_msgs/Header header

# Control Commands
float32 target_speed_rpm       # Target Speed in RPM
float32 target_steering_angle_deg # Target Steering Angle in Degrees
uint8 brake_pedal              # Brake Pedal Percentage (0-100)
uint8 parking_brake            # 0 = Park, 1 = Release
uint8 control_mode             # 0 = Remote, 1 = Auto

# Aux Commands
bool headlamp
bool left_net_catch
bool left_turn_light
bool right_net_catch
bool right_turn_light
bool flash_light               # Shan light / Burst flash
bool brake_light               # Stop lamp
bool emergency_stop            # Jiting
bool net_launch_enable         # Net capture launch enable
