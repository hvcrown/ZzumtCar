//
// Created by tb on 22-4-21.
//

#ifndef SRC_READ_DATA_H
#define SRC_READ_DATA_H

#include <iostream>
#include <string>
#include <fstream>
#include <sstream>
#include <iomanip> // 包含 std::fixed 和 std::setprecision
#include <chrono>
#include <Eigen/Dense>
#include "rclcpp/rclcpp.hpp"
#include "msg_out/msg/jzxyagrica.hpp"
#include "msg_out/msg/jzxyagricai.hpp"
#include "msg_out/msg/jzxyimu.hpp"
#include "msg_out/msg/jzxyins.hpp"
#include <chrono>

using namespace std;

#define IMUNAMENUM 10
#define INSNAMENUM 26
#define AGRICANAMENUM 29
#define AGRICAINAMENUM 57
#define AGRICAIOUTNUM 8

std::vector<string> split(const string& str, const string& delim);
void readIMUdata(const std::string &line, msg_out::msg::JZXYIMU &imuObs);
void readAGRICAdata(const std::string &line, msg_out::msg::JZXYAGRICA &gpsObs);
void readAGRICAIdata(const std::string &line, msg_out::msg::JZXYAGRICAI &agricaiObs);
void readINSdata(const std::string &line, msg_out::msg::JZXYINS &gpsObs);

#endif //SRC_READ_DATA_H
