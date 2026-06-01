# Dual Arm GZU ROS Workspace

双臂 UR3 视觉抓取实验工作空间，当前重点是固定 RealSense 相机、EasyHandEye 手眼标定、MoveIt 规划和 Robotiq 2F 夹爪完成红色物块抓取。

## 快速入口

- 操作总览：`README_Codex.md`
- 今日详细操作文档：`docs/2026-06-01_dual_ur3_operation_guide.docx`
- 右臂红块试错记录：`docs/red_block_grasp_trial_guide.md`
- 科研汇报 PPT：`docs/ur3_visual_grasp_mechanical_report.pptx`
- 科研汇报 PDF：`docs/ur3_visual_grasp_mechanical_report.pdf`
- 核心任务包：`src/dual_arm_tasks`

## 当前主流程

真实抓取前先确认网络、串口、External Control、TF、MoveIt 和夹爪状态。右臂红块抓取入口：

```bash
cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=full execute:=false
```

真实执行只在现场急停人员就位、RViz 轨迹确认安全后使用：

```bash
roslaunch dual_arm_tasks right_arm_visual_pick.launch phase:=full execute:=true yes:=true
```

## 现场注意

- 今天现场确认：`/dev/ttyUSB1` 控制右臂夹爪，`/dev/ttyUSB0` 控制左臂夹爪。
- 历史文档里串口映射出现过相反写法，每次开机都应重新确认。
- 不要跳过手眼标定和 readiness 检查，不要直接把相机坐标当作机器人 `base` 坐标。
