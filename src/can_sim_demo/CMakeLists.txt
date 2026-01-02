cmake_minimum_required(VERSION 3.5)
project(can_sim_demo)

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)

install(
  DIRECTORY resource
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
