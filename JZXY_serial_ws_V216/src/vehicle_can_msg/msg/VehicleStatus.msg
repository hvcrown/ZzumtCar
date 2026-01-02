std_msgs/Header header

# 0x701 Motion Feedback
float32 current_speed_rpm
float32 current_steering_angle_deg
uint8 current_brake_pedal
uint8 current_parking_brake

# 0x702 Aux Feedback
uint8 current_control_mode
bool headlamp_state
bool left_net_state
bool left_turn_state
bool right_net_state
bool right_turn_state
bool flash_light_state
bool brake_light_state
bool emergency_stop_state
bool net_launch_state

# 0x703 Electric Feedback
float32 battery_voltage        # Volts
float32 battery_current        # Amps
uint8 battery_soc              # Percentage
