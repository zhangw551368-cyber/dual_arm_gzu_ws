# 双臂 UR3 项目快速上下文

这个文件给新开的 Codex 窗口或现场同学快速了解 `/home/gzu/gzu_ws`。先读这里，再去看具体脚本。根目录是 ROS Noetic/catkin 工作空间，不是单一 git 仓库；部分 `src/*` 包内部各自带 `.git`。

来源参考：

- `双臂UR3机器人使用手册.docx`
- `src/dual_arm_tasks/README.md`
- `red_grasp/红色块抓取流程总结.html`
- 当前代码：`src/dual_arm_tasks`

## 最高优先级安全规则

真实机械臂相关命令必须谨慎。默认只做静态检查、规划、RViz 可视化，不要主动执行真实运动。

- `right_arm_visual_pick.launch` 默认 `execute:=false`，只规划，不动机械臂、不闭合夹爪。
- 任何带 `execute:=true` 的命令都会进入真实运动或夹爪动作路径，必须由用户明确要求，且现场急停人员就位。
- 真实执行前必须确认：工作区无人、急停可触达、右臂示教器运行 External Control、RViz 规划路径安全、速度低。
- 红块抓取不要直接跑完整 `execute:=true`。先 `phase:=approach` 到悬停点，肉眼确认后才 `phase:=grasp`。
- 不要跳过手眼标定；不要把相机坐标直接当机械臂 `base` 坐标。
- 如果看到串口、IP、夹爪映射不一致，先让现场确认，不要猜。

## 硬件与网络

主要任务是双 UR3 + 固定 RealSense + Robotiq 2F 夹爪的视觉抓取。

| 设备 | 地址/标识 |
| --- | --- |
| 控制 PC | `192.168.1.41` |
| 左臂 UR3 | `192.168.1.43` |
| 右臂 UR3 | `192.168.1.44` |
| UR16e | `192.168.1.102` |
| 3F gripper | `192.168.1.11` |
| 路由器 | `192.168.1.1` |

网络注意：

- 所有设备接路由器 LAN 口，不接 WAN 口。
- 控制 PC、左右 UR3 必须在 `192.168.1.xx` 同网段。
- 示教器 External Control 的 HOST IP 应是控制 PC，例如 `192.168.1.41`。
- 右臂/左臂连通性常用检查：

```bash
ping -c 3 192.168.1.44
ping -c 3 192.168.1.43
```

当前工作区注释和 `dual_arm_tasks/README.md` 中的夹爪串口映射：

```text
/dev/ttyUSB0: right-arm gripper
/dev/ttyUSB1: left-arm gripper
```

历史文档里也出现过相反写法或用 `/dev/ttyUSB1` 启右夹爪的命令。现场必须先检查：

```bash
ls -l /dev/ttyUSB* /dev/serial/by-id/
```

## 主要 ROS 包

| 路径 | 用途 |
| --- | --- |
| `src/ur_robot_driver` | UR 机器人驱动，含 `ur3_dual_bringup.launch` |
| `src/ur_description` | URDF/xacro/meshes，含双 UR3 模型 |
| `src/ur3_dual_moveit_config` | 双 UR3 MoveIt 配置、RViz 配置 |
| `src/dual_arm_tasks` | 本项目新增任务逻辑：红块检测、手眼标定入口、右臂视觉抓取 |
| `src/easy_handeye` | 手眼标定 |
| `src/aruco_ros` | ArUco 标定板检测 |
| `src/robotiq/robotiq_2f_gripper_control` | Robotiq 2F RTU 控制节点和消息 |
| `src/GRCNN` | 抓取网络/历史实验代码，不是当前红块抓取主路径 |
| `src/ur16e_moveit_config` | UR16e MoveIt 配置，可选设备 |

## 关键坐标与话题

MoveIt group/frame：

```text
right_arm group: right_arm
left_arm group: left_arm
planning frame: base
right tool frame: right_arm_tool0
left tool frame: left_arm_tool0
camera frame: camera_color_optical_frame
aruco marker frame: camera_marker
```

RealSense：

```text
/camera/color/image_raw
/camera/aligned_depth_to_color/image_raw
/camera/color/camera_info
```

红块检测/转换：

```text
/red_object/image
/red_object/pixel
/red_object/point_camera
/red_object/point_base
/red_object/markers
/red_object/cloud
```

右夹爪：

```text
/right_arm/Robotiq2FGripperRobotOutput
/right_arm/Robotiq2FGripperRobotInput
/right_gripper/preview_command
/right_gripper/joint_states
```

右 UR External Control：

```text
/right_arm/ur_hardware_interface/robot_program_running
```

## 环境初始化

ROS Noetic 使用系统 Python。Anaconda 混入时常见 `netifaces`、Qt 等问题，所以先退出 conda：

```bash
cd /home/gzu/gzu_ws
conda deactivate 2>/dev/null || true
source devel/setup.bash
```

静态检查常用：

```bash
python3 -m py_compile src/dual_arm_tasks/scripts/right_arm_visual_pick.py
roslaunch --nodes dual_arm_tasks right_arm_visual_pick.launch
roslaunch --nodes dual_arm_tasks right_arm_pick_system.launch start_rviz:=true
```

## 双臂基础启动

只启动双 UR3 驱动：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch ur_robot_driver ur3_dual_bringup.launch
```

只启动 MoveIt：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch ur3_dual_moveit_config move_group.launch
```

RViz：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch ur3_dual_moveit_config moveit_rviz.launch
```

手册里的基础流程是驱动、MoveIt、RViz 分终端启动。当前右臂红块抓取推荐用 `dual_arm_tasks/right_arm_pick_system.launch` 汇总启动。

## 右臂红色物块抓取主路径

当前目标：固定 RealSense eye-on-base 观察绿色传送带/工作区中的红色长方体，用右侧 UR3 + Robotiq 2F 夹爪抓取。

核心文件：

| 文件 | 作用 |
| --- | --- |
| `src/dual_arm_tasks/config/right_arm_visual_pick.yaml` | 右臂抓取参数、HSV、ROI、TCP 偏置、速度、容差 |
| `src/dual_arm_tasks/scripts/right_arm_visual_pick.py` | 视觉估计、MoveIt 规划、分阶段执行 |
| `src/dual_arm_tasks/launch/right_arm_visual_pick.launch` | 抓取入口，默认只规划 |
| `src/dual_arm_tasks/launch/right_arm_pick_system.launch` | 相机、驱动、MoveIt、视觉、右夹爪、RViz 汇总启动 |
| `src/dual_arm_tasks/scripts/right_arm_pick_readiness.py` | TF/红块/External Control/MoveIt/夹爪状态检查 |
| `src/dual_arm_tasks/launch/right_arm_vision_pipeline.launch` | 发布标定 TF、红块检测、坐标转换、RViz marker |

当前抓取脚本的安全设计：

- 默认 `execute:=false`。
- 只规划时会发布 RViz planned path 和夹爪 preview，不发真实运动。
- `execute:=true` 时还会要求输入 `EXECUTE`，除非传了 `yes:=true`。
- 靠近物体的 `grasp/lift/shift_right` 使用笛卡尔路径。
- 真实抓取后要求 Robotiq `gOBJ==2` 检测到物体，没检测到会打开夹爪并停止。
- 配置里低速：`velocity_scaling: 0.05`、`acceleration_scaling: 0.05`。

### 只规划流程

终端 1：启动系统，但禁用真实夹爪动作，适合只看 RViz 规划。

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_system.launch \
  start_left_arm:=false \
  start_gripper:=false \
  activate_gripper:=false \
  start_rviz:=true \
  moveit_controller_manager:=simple
```

终端 2：检查状态，跳过真实夹爪。

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_readiness.launch skip_gripper:=true timeout:=10
```

终端 3：只规划整条路径。

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=full execute:=false
```

RViz 中应看到：

- 双 UR3 模型和右臂状态正常。
- 红块 marker 在 `/red_object/markers`。
- 规划轨迹显示 `pre_grasp -> grasp -> lift -> shift_right`。
- 夹爪方向与红块侧抓方向一致，不碰桌面、相机、左臂或其他结构。

### 真实执行流程

只有现场确认安全后才使用。先启动真实系统：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_system.launch \
  start_left_arm:=false \
  right_gripper_device:=/dev/ttyUSB0 \
  start_rviz:=true \
  moveit_controller_manager:=simple
```

检查必须无 `[FAIL]`：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_readiness.launch timeout:=10
```

先到悬停点，不下降：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=approach execute:=true
```

现场肉眼确认悬停点正确后，从悬停点继续抓取：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=grasp execute:=true
```

多次 `approach` 稳定后，才考虑完整执行：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch execute:=true
```

## 手眼标定

当前 RealSense 是固定相机，属于 eye-on-base。右臂标定结果默认读取：

```text
/home/gzu/.ros/easy_handeye/ur3_right_realsense_handeyecalibration_eye_on_base.yaml
```

仓库里也有历史备份：

```text
red_grasp/ur3_right_realsense_handeyecalibration_eye_on_base.yaml
red_grasp/ur3_left_realsense_handeyecalibration_eye_on_base.yaml
```

标定板：

- 单个 ArUco，`DICT_4X4_250`，`ID=100`。
- 黑色方块边长 `0.12 m`。
- 打印 100% 实际大小。
- 标定板要刚性固定到右臂末端不动外壳，不能贴在活动手指上。

右臂标定入口：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks calibrate_right_arm_camera.launch
```

验证标记识别：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
rosrun tf tf_echo camera_color_optical_frame camera_marker
```

采样原则：

- 用示教器手动慢速移动，`freehand_robot_movement=true`，不要自动移动机械臂。
- 至少 12 个姿态，建议 20 个左右。
- 姿态覆盖上下、左右、远近和不同旋转角度。
- 每次 `Take Sample` 前确保 ArUco 完整、清晰、稳定在画面中。
- 然后 `Compute`、`Save`。

发布保存后的右臂相机 TF：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks publish_right_arm_camera_tf.launch
```

## 视觉红块检测

单独启动 RealSense：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch realsense2_camera rs_camera.launch align_depth:=true enable_sync:=true
```

单独启动右臂视觉管线：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_vision_pipeline.launch
```

查看红块 base 坐标：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
rostopic echo -n 1 /red_object/point_base
```

查看图像：

```bash
cd /home/gzu/gzu_ws
source devel/setup.bash
rosrun rqt_image_view rqt_image_view
```

常看话题：

- `/camera/color/image_raw`
- `/camera/aligned_depth_to_color/image_raw`
- `/red_object/image`
- `/aruco_single/result`

红块检测参数在：

```text
src/dual_arm_tasks/config/red_object_detector.yaml
src/dual_arm_tasks/config/right_arm_visual_pick.yaml
```

当前使用 HSV + ROI + 深度，不是 YOLO/GRCNN 主路径。若 `/red_object/image` 没有绿色框，优先调 HSV/ROI 和光照。

## 已知容易出错点

| 现象 | 常见原因 | 处理 |
| --- | --- | --- |
| `camera_marker does not exist` | ArUco 没识别到、ID/尺寸/字典不匹配、标记不完整或反光 | 看 `/camera/color/image_raw` 和 `/aruco_single/result`，确认 `ID=100`、`markerSize=0.12` |
| `/red_object/point_camera` 无输出 | 红色检测到但深度无效，或没开对齐深度 | RealSense 用 `align_depth:=true enable_sync:=true` |
| `/red_object/point_base` 无输出 | 缺少 base 到 camera 的 TF，或转换节点没启动 | 启 `publish_right_arm_camera_tf.launch` 和 `transform_red_object.launch` |
| 右臂真实执行失败 | 右臂示教器没有运行 External Control，或 MoveIt/驱动未连接 | 运行 `right_arm_pick_readiness.launch`，看 `/right_arm/ur_hardware_interface/robot_program_running` |
| 夹爪无响应 | 串口不对、权限不足、未激活、话题名不对 | 先查 `/dev/ttyUSB*`，再确认右夹爪设备；必要时现场处理权限 |
| Python 报 Anaconda/netifaces | ROS Noetic Python 与 conda 混用 | `conda deactivate` 后重新 `source devel/setup.bash` |
| 夹爪碰倒红块 | 手眼标定误差、TCP 偏置错、目标点偏、没先 approach | 重做标定，实测 `tool_to_grasp_center`，用 `target_offset` 做毫米级补偿 |

## 调参位置

右臂视觉抓取：

```text
src/dual_arm_tasks/config/right_arm_visual_pick.yaml
```

特别关注：

- `tool_to_grasp_center`: `right_arm_tool0` 到两指内侧抓取中心的偏置，当前约 `0.130 m`。
- `target_offset`: base 坐标下的小补偿，单位米。
- `pre_grasp_clearance`: 悬停距离。
- `orientation_quaternion`: 夹爪侧抓姿态。
- `approach_vector`: 靠近方向。
- `target_max_spread` / `target_max_shift`: 视觉稳定性门限。
- HSV/ROI 参数：`red_low_*`、`red_high_*`、`roi_*`。

只要每次偏差方向一致，先记录实际偏差，再用 `target_offset` 小步补偿。不要大幅改姿态或一次改太多参数。

## 给后续 Codex 的建议流程

如果用户问红块抓取、手眼标定、MoveIt/RViz 规划：

1. 先读本文件和 `src/dual_arm_tasks/README.md`。
2. 再读相关 launch/config/script，不要直接运行真实硬件命令。
3. 默认提供只规划命令；真实 `execute:=true` 单独列出，并明确现场安全条件。
4. 修改代码后至少跑：

```bash
python3 -m py_compile src/dual_arm_tasks/scripts/right_arm_visual_pick.py
roslaunch --nodes dual_arm_tasks right_arm_visual_pick.launch
roslaunch --nodes dual_arm_tasks right_arm_pick_system.launch start_rviz:=true
```

5. 如果要验证 ROS master/话题/RViz，需要现场环境支持；当前普通沙箱通常没有真实 `/dev/ttyUSB*`、ROS master 和显示。

