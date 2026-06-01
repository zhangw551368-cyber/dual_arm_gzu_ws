# 右臂红色物块视觉抓取试错操作文档

日期：2026-06-01  
工作空间：`/home/gzu/gzu_ws`

## 1. 当前目标

实现右臂对相机视野内红色物块的真实抓取，并通过多次小步试错修正“相机识别点”和“右夹爪实际抓取中心”之间的误差。

本流程不是一次固定参数的演示，而是一个安全试错闭环：

1. 相机识别红色物块。
2. MoveIt 规划右臂从初始位到抓取位。
3. 右夹爪执行闭合。
4. 若夹爪检测到物体，停止在成功抓取后的抬升/右移状态。
5. 若识别失败、规划失败或没有夹住，自动打开夹爪，先后撤并抬高，再回到本次尝试开始时的位置。
6. 操作者重新摆好红块后，再执行下一次试错。

## 2. 现场确认的重要结论

### 夹爪串口

旧 README 中曾写：

```text
/dev/ttyUSB0: right-arm gripper
/dev/ttyUSB1: left-arm gripper
```

但今天现场真实现象表明：使用 `/dev/ttyUSB0` 时闭合的是左臂夹爪；切换到 `/dev/ttyUSB1` 后，右臂夹爪才响应。

因此当前这套试错流程应按现场实测使用：

```text
/dev/ttyUSB1: 右臂夹爪
/dev/ttyUSB0: 左臂夹爪
```

后续每次开机最好先用小幅开合命令确认串口映射，不要只相信历史文档。

### 当前关键配置

文件：

```text
src/dual_arm_tasks/config/right_arm_visual_pick.yaml
src/dual_arm_tasks/config/red_object_detector.yaml
src/dual_arm_tasks/scripts/right_arm_visual_pick.py
```

当前试错相关参数：

```yaml
tool_to_grasp_center: 0.050
pre_grasp_clearance: 0.250
failure_retreat_distance: 0.080
failure_lift_distance: 0.080
target_offset: [0.0, 0.0, 0.0]
roi_y_max: 720
```

含义：

- `tool_to_grasp_center`：最终抓取时，工具坐标到估计物块中心的距离。越小，右夹爪越深入红块方向。
- `pre_grasp_clearance`：悬停点距离最终抓取点的距离。当前加大到 `0.250`，避免悬停时挡住相机。
- `failure_retreat_distance`：失败后先沿远离红块方向后撤 `8 cm`。
- `failure_lift_distance`：失败后再抬高 `8 cm`。
- `target_offset`：相机识别点到实际抓取点的手动补偿。一次只改一个轴，建议每次 `0.01-0.03 m`。
- `roi_y_max: 720`：红块被拉近后在图像底部，旧的 `680` 会切掉物块下半部分，导致识别失败。

## 3. 启动流程

所有终端先统一环境：

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
```

### 终端 1：启动右臂 driver

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch ur_robot_driver ur3_dual_bringup.launch \
  start_left_arm:=false \
  start_right_arm:=true
```

启动后在右臂示教器运行 External Control 程序。

检查：

```bash
rostopic echo -n 1 /right_arm/joint_states
rostopic echo -n 1 /right_arm/ur_hardware_interface/robot_program_running
```

`robot_program_running` 必须是：

```text
data: True
```

### 终端 2：启动相机、MoveIt、RViz、右夹爪

注意这里明确传入 `right_gripper_device:=/dev/ttyUSB1`。

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_system.launch \
  start_robot:=false \
  start_left_arm:=false \
  start_gripper:=true \
  activate_gripper:=true \
  right_gripper_device:=/dev/ttyUSB1 \
  start_rviz:=true \
  moveit_controller_manager:=simple_right
```

期望输出：

```text
You can start planning now!
RealSense Node Is Up!
Right gripper activation command sequence finished
```

### 终端 3：readiness 检查

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_pick_readiness.launch timeout:=10
```

必须没有 `[FAIL]`。期望看到：

```text
[OK] TF base <- right_arm_tool0
[OK] TF base <- camera_color_optical_frame
[OK] red block base point ...
[OK] right UR External Control
[OK] right gripper status gACT=1 gSTA=3 gFLT=0
Readiness check passed
```

## 4. 只规划预演

真实抓取前可以先跑一次只规划：

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=full execute:=false
```

成功日志类似：

```text
Stable contour-depth red block in base: x=... y=... z=...
Planned pre_grasp ...
Planned Cartesian grasp ...
Gripper command: close rPR=210
Planned Cartesian lift ...
Planned Cartesian shift_right ...
Plan-only mode completed...
```

## 5. 最后一步：真实试错抓取

确认：

- 现场有人看急停。
- 红块已经重新摆好。
- 右夹爪处于打开状态。
- 右臂在你希望失败后返回的初始位置。

执行：

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=full execute:=true yes:=true
```

这个命令会一次性执行：

```text
识别红块 -> 打开右夹爪 -> 到悬停点 -> 重新识别红块 -> 直线下降抓取 -> 右夹爪闭合 -> 检查夹持 -> 抬升 -> 右移
```

如果失败，脚本会自动执行：

```text
打开右夹爪 -> 远离红块方向后撤 8 cm -> 抬高 8 cm -> 回到本次命令启动时的关节位
```

失败回退完成后，你重新摆好红块，再重复同一个真实抓取命令。

## 6. 日志判断

### 成功

如果夹住物体，期望看到：

```text
Grasp detected: gOBJ=2 gPO=...
Planned Cartesian lift ...
Planned Cartesian shift_right ...
```

看到 `gOBJ=2` 后应暂停，不要继续试错。

### 空抓

今天多次看到：

```text
No object detected after close: gOBJ=3 gPO=210
```

含义：

- `gOBJ=3`：夹爪闭合到目标位置。
- `gPO=210`：已经接近完全闭合。
- 结论：夹爪没有夹到红块，通常是抓取中心和红块实际位置不重合。

此时脚本会自动回退。回退后可按第 7 节调参。

### 悬停后看不到红块

日志：

```text
Red block target was not visible long enough
```

原因可能是：

- 悬停点太近，夹爪挡住相机。
- 红块移动后处在 ROI 边缘。
- 光照或姿态导致红色轮廓被过滤。

对应处理：

- 增大 `pre_grasp_clearance`，例如 `0.220 -> 0.250`。
- 确认 `roi_y_max: 720`。
- 重新摆正红块。

### 笛卡尔下降路径不完整

日志：

```text
Incomplete Cartesian path for grasp: 95.6%
```

含义：当前目标点可能太偏或路径接近碰撞/奇异区域。不要强行执行。

对应处理：

- 撤销刚才的横向偏置。
- 每次只改 `target_offset` 的一个方向，步长不超过 `0.03 m`。

## 7. 试错调参建议

每次只改一个参数，改完跑一次 `phase:=full execute:=true yes:=true`。

### 抓空，但没有碰到红块

优先调：

```yaml
tool_to_grasp_center
```

经验：

- 数值变小：右夹爪最终更深入红块方向。
- 数值变大：右夹爪离红块更远。

建议步长：

```text
0.130 -> 0.110 -> 0.080 -> 0.050
```

当前已经试到：

```yaml
tool_to_grasp_center: 0.050
```

如果仍空抓，再考虑平面偏置。

### 平面内左右偏

调：

```yaml
target_offset: [x, y, z]
```

建议：

- `x` 每次改 `0.01-0.03`。
- 正负方向都要试，但一次只试一个方向。
- 今天 `x:+0.030` 仍空抓，`x:-0.030` 出现笛卡尔路径不完整，因此当前先回到 `x:0.0`。

### 高度偏差

如果夹爪明显高于或低于红块中心，调：

```yaml
target_offset: [0.0, 0.0, 0.010]
```

或：

```yaml
target_offset: [0.0, 0.0, -0.010]
```

高度方向每次建议只改 `1 cm`。

## 8. 当前已实现的安全保护

脚本：

```text
src/dual_arm_tasks/scripts/right_arm_visual_pick.py
```

已经加入：

- 单帧目标越界过滤，避免坏深度污染稳定目标。
- 红块点云尺寸异常过滤，避免深度噪声导致中心跳变。
- 失败自动回退：
  - 识别不到红块；
  - 目标不稳定；
  - 笛卡尔路径不完整；
  - 夹爪闭合后没有检测到物体。
- 回退动作：
  - 打开右夹爪；
  - 远离红块方向后撤；
  - 抬高；
  - 回到命令启动时的关节位。

## 9. 明天演示建议顺序

1. 红块放在相机能看到的位置，不要太靠近图像边缘。
2. 先跑 readiness。
3. 跑 `execute:=false`，在 RViz 看完整轨迹。
4. 确认右夹爪串口是 `/dev/ttyUSB1`。
5. 跑真实 `phase:=full execute:=true yes:=true`。
6. 如果失败，让脚本自动回退，重新摆红块，再继续试。
7. 一旦出现 `Grasp detected: gOBJ=2`，停止试错，保留成功状态用于汇报。

