# 右臂固定位置物体抓取全流程

记录日期：2026-06-08

本文记录双臂 UR3 连接、右臂 Robotiq 夹爪激活、右臂固定物块抓取执行流程，以及更换物体位置后的复现方法。

## 1. 使用文件

固定抓取配置：

```bash
/home/gzu/gzu_ws/right_arm_fixed_pick_place_io_template.yaml
```

固定抓取脚本：

```bash
/home/gzu/gzu_ws/src/dual_arm_tasks/scripts/single_arm_pick_place.py
```

当前配置使用：

```yaml
arm_group: right_arm
planning_frame: right_arm_base
end_effector_link: right_arm_tool0
pose_target_is_tcp: true
tcp_offset_from_end_effector: [0.0, 0.0, 0.155]
use_joint_targets_from_ik: true
gripper_mode: robotiq_topic
gripper_topic: /right_arm/Robotiq2FGripperRobotOutput
```

说明：

- 示教采集的是 `right_arm_base -> right_arm_tool0_controller`。
- MoveIt 控制的是 `right_arm_tool0`。
- `right_arm_tool0_controller` 相对 `right_arm_tool0` 约沿 tool0 z 轴偏移 `0.155 m`，脚本会自动换算。

## 2. 启动双臂连接

终端 1：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

# 机械臂激活程序
roslaunch ur_robot_driver ur3_dual_bringup.launch
```

启动后检查右臂程序是否运行：

```bash
rostopic echo -n 1 /right_arm/ur_hardware_interface/robot_program_running
```

期望输出：

```text
data: True
```

检查安全模式：

```bash
rostopic echo -n 1 /right_arm/ur_hardware_interface/safety_mode
```

期望输出：

```text
mode: 1
```

## 3. 启动 MoveIt

终端 2：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

roslaunch ur3_dual_moveit_config move_group.launch moveit_controller_manager:=simple_right
```

检查右臂控制器：

```bash
rosservice call /right_arm/controller_manager/list_controllers
```

应看到：

```text
scaled_pos_joint_traj_controller
state: "running"
```

## 4. 启动右臂夹爪

终端 3：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

PYTHONPATH=/home/gzu/gzu_ws/src/robotiq/robotiq_modbus_rtu/src:$PYTHONPATH \
rosrun robotiq_2f_gripper_control Robotiq2FGripperRtuNode_right.py \
/dev/serial/by-id/usb-FTDI_USB_TO_RS-485_DA6ACQ6P-if00-port0
```

说明：

- `DA6ACQ6P` 是当前记录中使用的右夹爪 RS485 设备。
- 如果串口变化，先运行：

```bash
ls -l /dev/serial/by-id/
```

## 5. 激活右臂夹爪

终端 4：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

rosrun dual_arm_tasks activate_right_gripper.py \
  _command_topic:=/right_arm/Robotiq2FGripperRobotOutput \
  _open_position:=0 \
  _speed:=120 \
  _force:=80
```

检查夹爪状态：

```bash
rostopic echo -n 1 /right_arm/Robotiq2FGripperRobotInput
```

正常状态示例：

```text
gACT: 1
gSTA: 3
gFLT: 0
gPR: 0
```

含义：

- `gACT: 1` 表示夹爪已激活。
- `gSTA: 3` 表示激活完成。
- `gFLT: 0` 表示无故障。
- `gPR: 0` 表示当前目标开口位置为打开。

## 6. 检查 TF

右臂 TCP 当前姿态：

```bash
rosrun tf tf_echo right_arm_base right_arm_tool0_controller
```

示例输出：

```text
- Translation: [-0.298, 0.191, 0.541]
- Rotation: in Quaternion [-0.037, 0.378, 0.605, 0.700]
            in RPY (radian) [0.518, 0.611, 1.592]
            in RPY (degree) [29.679, 35.026, 91.216]
```

填入 YAML 时不要填 `At time`，只填：

```yaml
translation: [...]
quaternion: [...]
rpy_radian: [...]
rpy_degree: [...]
```

## 7. 固定抓取配置格式

配置文件路径：

```bash
/home/gzu/gzu_ws/right_arm_fixed_pick_place_io_template.yaml
```

每个点的格式：

```yaml
grasp:
  translation: [0.011, 0.561, 0.211]
  quaternion: [-0.151, 0.335, 0.309, 0.877]
  rpy_radian: [-0.079, 0.749, 0.647]
  rpy_degree: [-4.510, 42.895, 37.089]
```

必需的 7 个点：

```text
home       安全初始点，开始和结束都回到这里
pre_grasp 物体上方预备点
grasp     抓取点，夹爪在这里闭合
lift      抓取后抬起点
pre_place 放置上方预备点
place     放置点，夹爪在这里打开
retreat   放置后退回点
```

## 8. 执行前规划检查

先只规划，不执行真机：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

rosrun dual_arm_tasks single_arm_pick_place.py \
  --config /home/gzu/gzu_ws/right_arm_fixed_pick_place_io_template.yaml
```

如果成功，会看到类似：

```text
Planned home
Planned pre_grasp
Planned grasp
Gripper command: close
Planned lift
Planned pre_place
Planned place
Gripper command: open
Planned retreat
Planned home
Pick-and-place cycle complete.
```

没有 `--execute` 时不会动真机，也不会真正驱动夹爪。

## 9. 真机执行

确认：

- 急停可触达。
- 右臂示教器 External Control 正在运行。
- 桌面和机械臂运动范围内无人手、无障碍。
- 夹爪已激活。
- plan-only 已经成功。

执行：

```bash
conda deactivate
source /home/gzu/gzu_ws/devel/setup.bash

rosrun dual_arm_tasks single_arm_pick_place.py \
  --config /home/gzu/gzu_ws/right_arm_fixed_pick_place_io_template.yaml \
  --execute --yes
```

2026-06-08 本次验证中，流程已成功执行两次：

```text
open -> home -> pre_grasp -> grasp -> close -> lift -> pre_place -> place -> open -> retreat -> home
```

## 10. 更换物体位置后的复现

如果只是物体位置改变，通常只需要修改 YAML 的 `poses`。

建议流程：

1. 先把配置里的 `enabled` 临时改成 `false`，避免误执行未检查的新点。
2. 启动双臂、MoveIt、右夹爪，并激活右夹爪。
3. 用示教器把右臂移动到新的 `pre_grasp`。
4. 运行：

```bash
rosrun tf tf_echo right_arm_base right_arm_tool0_controller
```

5. 把输出的 `Translation`、`Quaternion`、`RPY` 填入：

```yaml
poses:
  pre_grasp:
    translation: [...]
    quaternion: [...]
    rpy_radian: [...]
    rpy_degree: [...]
```

6. 移动到新的 `grasp`，同样采集并填写。
7. 移动到新的 `lift`，同样采集并填写。
8. 如果放置位置也改变，继续采集并填写 `pre_place`、`place`、`retreat`。
9. `home` 如果仍然安全，可以不改；如果工作台布局改变，重新示教 `home`。
10. 先执行 plan-only。
11. plan-only 成功后，把 `enabled` 改成 `true`，再执行真机。

简单判断：

- 只换抓取物位置：主要改 `pre_grasp`、`grasp`、`lift`。
- 只换放置位置：主要改 `pre_place`、`place`、`retreat`。
- 工作空间或避障路径改变：连 `home` 也重新采集。

## 11. 常见问题

### 夹爪不动作

检查右夹爪节点是否在线：

```bash
rosnode list | grep right_robotiq2FGripper
```

检查话题连接：

```bash
rostopic info /right_arm/Robotiq2FGripperRobotOutput
rostopic info /right_arm/Robotiq2FGripperRobotInput
```

正常应看到：

```text
/right_robotiq2FGripper subscribes to /right_arm/Robotiq2FGripperRobotOutput
/right_robotiq2FGripper publishes /right_arm/Robotiq2FGripperRobotInput
```

重新激活：

```bash
rosrun dual_arm_tasks activate_right_gripper.py \
  _command_topic:=/right_arm/Robotiq2FGripperRobotOutput \
  _open_position:=0 \
  _speed:=120 \
  _force:=80
```

### MoveIt 找不到 right_arm

说明 `move_group` 没启动，执行：

```bash
roslaunch ur3_dual_moveit_config move_group.launch moveit_controller_manager:=simple_right
```

### TF 采集坐标系混乱

本流程采集：

```bash
rosrun tf tf_echo right_arm_base right_arm_tool0_controller
```

不要混用：

```bash
rosrun tf tf_echo base right_arm_tool0
```

原因是当前 YAML 已经设置：

```yaml
planning_frame: right_arm_base
pose_target_is_tcp: true
tcp_offset_from_end_effector: [0.0, 0.0, 0.155]
```

脚本会自动把 `tool0_controller` 的 TCP 位姿换算成 MoveIt 的 `right_arm_tool0` 目标。

### 规划超时

当前脚本使用：

```yaml
use_joint_targets_from_ik: true
planning_time: 20.0
```

如果仍然超时：

1. 先确认每个 pose 的 `quaternion` 是 4 个数。
2. 确认 `rpy_radian` 没填成 degree。
3. 降低抓取点高度变化幅度。
4. 重新示教 `home`，让它更接近当前动作区域。

## 12. 停止系统

如果只停止执行脚本，等待脚本完成即可。

如果要关闭系统，可在对应终端按 `Ctrl-C`：

1. 固定抓取脚本终端。
2. 右夹爪 RTU 节点终端。
3. MoveIt `move_group` 终端。
4. `ur3_dual_bringup.launch` 终端。

关闭前确保机械臂处于安全位置。
