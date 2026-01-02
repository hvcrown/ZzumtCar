# vehicle_can_interface demos

快速示例：三个 demo 演示如何通过 Topic 控制车辆（发布 `VehicleCommand`）并监听 `VehicleStatus`。

文件：
- `demo_forward_stop.py`：发布前进（100 RPM）持续若干秒，然后发送停止命令。
- `demo_turn.py`：发布原地转向（角度 30°）持续若干秒，然后停止。
- `demo_auto_sequence.py`：自动序列：前进 -> 右转 -> 再前进 -> 停止。

运行前准备：
1. 打开车辆电源与遥控器，切换到自主模式（CH6）。
2. 启动驱动节点：

```bash
ros2 launch vehicle_can_interface vehicle_interface.launch.py
```
运行 demo（在 source 了你的 ROS2 + 工作区 `install/setup.bash` 后）：
```bash
python3 src/vehicle_can_interface/vehicle_can_interface/demos/demo_forward_stop.py
python3 src/vehicle_can_interface/vehicle_can_interface/demos/demo_turn.py
python3 src/vehicle_can_interface/vehicle_can_interface/demos/demo_auto_sequence.py
```

注意：在使用 `demo` 控制车辆时，`VehicleCommand.control_mode` 必须为 `1`（自动模式）。

结束后关闭 can0：

```bash
sudo ip link set can0 down
```
