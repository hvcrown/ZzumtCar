//
// Created by tb on 22-4-5.
//

#ifndef ROS2_WS_SERIAL_DEMO_H
#define ROS2_WS_SERIAL_DEMO_H

#include "read_data.h"

serial::Serial sp;

//INS消息
msg_out::msg::JZXYINS insObs;
//GPS消息
msg_out::msg::JZXYAGRICA agricaObs;
//GPS消息2
msg_out::msg::JZXYAGRICAI agricaiObs;
//IMU消息
msg_out::msg::JZXYIMU imuObs;

#endif //ROS2_WS_SERIAL_DEMO_H
