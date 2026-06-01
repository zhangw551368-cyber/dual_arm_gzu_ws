#!/usr/bin/env python3
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path("/home/gzu/gzu_ws")
OUT = ROOT / "docs" / "red_block_grasp_report.pptx"
IMG_SIDE = ROOT / "7615acf042ca3f058822cb51259317eb.jpg"
IMG_TOP = ROOT / "25ed93bea61b86b6624239b7ea1e1732.jpg"


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

TITLE_COLOR = RGBColor(32, 55, 78)
ACCENT = RGBColor(198, 40, 40)
MUTED = RGBColor(96, 105, 112)
BG = RGBColor(248, 250, 252)


def set_bg(slide, color=BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.35), Inches(12.2), Inches(0.55))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TITLE_COLOR
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.58), Inches(0.92), Inches(12.0), Inches(0.32))
        st = sub.text_frame
        st.clear()
        sp = st.paragraphs[0]
        sp.text = subtitle
        sp.font.name = "Microsoft YaHei"
        sp.font.size = Pt(12)
        sp.font.color.rgb = MUTED


def add_footer(slide, idx):
    line = slide.shapes.add_shape(1, Inches(0.55), Inches(7.08), Inches(12.25), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(222, 226, 230)
    line.line.color.rgb = RGBColor(222, 226, 230)
    box = slide.shapes.add_textbox(Inches(0.58), Inches(7.13), Inches(11.8), Inches(0.25))
    p = box.text_frame.paragraphs[0]
    p.text = f"UR3 右臂红色物块视觉抓取试错流程 | 2026-06-01 | {idx}"
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(9)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_bullets(slide, items, x, y, w, h, size=18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.clear()
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(size)
        p.font.color.rgb = RGBColor(35, 39, 42)
        p.space_after = Pt(8)
    return box


def add_code(slide, text, x, y, w, h, size=12):
    box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(30, 34, 38)
    box.line.color.rgb = RGBColor(30, 34, 38)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.12), Inches(w - 0.36), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Consolas"
    p.font.size = Pt(size)
    p.font.color.rgb = RGBColor(235, 240, 245)


def add_image_fit(slide, path, x, y, w, h):
    path = Path(path)
    with Image.open(path) as im:
        iw, ih = im.size
    box_ratio = w / h
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        draw_w = w
        draw_h = w / img_ratio
        dx = 0
        dy = (h - draw_h) / 2
    else:
        draw_h = h
        draw_w = h * img_ratio
        dx = (w - draw_w) / 2
        dy = 0
    slide.shapes.add_picture(str(path), Inches(x + dx), Inches(y + dy), width=Inches(draw_w), height=Inches(draw_h))


def add_card(slide, title, body, x, y, w, h):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
    shape.line.color.rgb = RGBColor(226, 232, 240)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.15), Inches(w - 0.36), Inches(h - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = TITLE_COLOR
    p2 = tf.add_paragraph()
    p2.text = body
    p2.font.name = "Microsoft YaHei"
    p2.font.size = Pt(12)
    p2.font.color.rgb = RGBColor(52, 58, 64)
    p2.space_before = Pt(8)


def slide_title():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, RGBColor(245, 247, 250))
    add_image_fit(slide, IMG_SIDE, 0, 0, 13.333, 7.5)
    overlay = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = RGBColor(0, 0, 0)
    overlay.fill.transparency = 45
    overlay.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.65), Inches(4.8), Inches(11.6), Inches(1.1))
    p = box.text_frame.paragraphs[0]
    p.text = "双臂 UR3 红色物块视觉抓取试错"
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    sub = slide.shapes.add_textbox(Inches(0.68), Inches(5.75), Inches(11.2), Inches(0.45))
    sp = sub.text_frame.paragraphs[0]
    sp.text = "RealSense + EasyHandEye + MoveIt + Robotiq 2F | 失败自动回退保护"
    sp.font.name = "Microsoft YaHei"
    sp.font.size = Pt(16)
    sp.font.color.rgb = RGBColor(235, 240, 245)


def normal_slide(title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, title, subtitle)
    add_footer(slide, len(prs.slides))
    return slide


slide_title()

s = normal_slide("任务目标", "面向明天实机汇报的可复现流程")
add_bullets(
    s,
    [
        "目标：右臂识别相机视野中的红色物块，并完成真实夹取。",
        "难点：手眼标定仍存在厘米级误差，红块靠近后容易位于图像底部或被夹爪遮挡。",
        "策略：保留现场急停，使用多次小步试错修正抓取参数。",
        "结果：已经实现真实运动、右夹爪控制、失败自动后撤抬高并回初始位。"
    ],
    0.8, 1.45, 11.8, 4.8
)

s = normal_slide("系统组成")
add_card(s, "感知", "RealSense D435I；HSV 红色分割；aligned depth；点云转 base 坐标。", 0.75, 1.35, 3.7, 1.4)
add_card(s, "标定", "读取 ~/.ros/easy_handeye 下的右臂 eye-on-base 标定结果。", 4.8, 1.35, 3.7, 1.4)
add_card(s, "规划", "MoveIt right_arm；先到 pre_grasp，再执行笛卡尔下降、抬升和右移。", 8.85, 1.35, 3.7, 1.4)
add_card(s, "执行", "UR External Control + scaled_pos_joint_traj_controller；Robotiq 2F 夹爪。", 0.75, 3.2, 3.7, 1.4)
add_card(s, "安全", "识别/规划/夹持失败时打开夹爪，先后撤抬高，再回本次启动位。", 4.8, 3.2, 3.7, 1.4)
add_card(s, "调参", "一次只改一个参数：抓取深度、悬停距离、target_offset。", 8.85, 3.2, 3.7, 1.4)

s = normal_slide("关键问题与修正")
add_bullets(
    s,
    [
        "夹爪串口：现场确认 /dev/ttyUSB0 会动左夹爪，右臂夹爪应使用 /dev/ttyUSB1。",
        "ROI 问题：红块拉近后位于图像底部，旧 roi_y_max=680 会切掉物块下半部分。",
        "识别保护：加入单帧目标越界过滤、红块点云尺寸异常过滤。",
        "回退保护：失败时不再停在物体附近，而是后撤 8 cm、抬高 8 cm、回到起点。"
    ],
    0.8, 1.35, 6.0, 4.9,
    size=16
)
add_image_fit(s, IMG_TOP, 7.15, 1.35, 5.3, 4.8)

s = normal_slide("当前试错参数")
add_code(
    s,
    """right_arm_visual_pick.yaml

tool_to_grasp_center: 0.050
pre_grasp_clearance: 0.250
failure_retreat_distance: 0.080
failure_lift_distance: 0.080
target_offset: [0.0, 0.0, 0.0]
roi_y_max: 720

right_gripper_device:=/dev/ttyUSB1""",
    0.85, 1.45, 5.4, 4.65, size=15
)
add_bullets(
    s,
    [
        "tool_to_grasp_center 越小，最终夹爪越向红块深入。",
        "pre_grasp_clearance 加大，悬停时更不容易遮挡相机。",
        "target_offset 用于修正相机坐标与实际夹爪中心的偏差。",
        "所有失败分支都会自动回退，便于操作者重新摆放红块。"
    ],
    6.75, 1.5, 5.6, 4.4, size=16
)

s = normal_slide("启动命令")
add_code(
    s,
    """# 终端 1：右臂 driver
roslaunch ur_robot_driver ur3_dual_bringup.launch \\
  start_left_arm:=false start_right_arm:=true

# 终端 2：相机 + MoveIt + RViz + 右夹爪
roslaunch dual_arm_tasks right_arm_pick_system.launch \\
  start_robot:=false start_left_arm:=false \\
  start_gripper:=true activate_gripper:=true \\
  right_gripper_device:=/dev/ttyUSB1 \\
  start_rviz:=true moveit_controller_manager:=simple_right

# 终端 3：readiness
roslaunch dual_arm_tasks right_arm_pick_readiness.launch timeout:=10""",
    0.8, 1.25, 11.8, 5.5, size=12
)

s = normal_slide("最后一步：真实试错抓取")
add_code(
    s,
    """cd /home/gzu/gzu_ws
source /home/gzu/anaconda3/etc/profile.d/conda.sh
conda deactivate || true
source devel/setup.bash

roslaunch dual_arm_tasks right_arm_visual_pick.launch \\
  phase:=full execute:=true yes:=true""",
    0.85, 1.45, 6.0, 2.8, size=15
)
add_bullets(
    s,
    [
        "执行完整流程：识别 -> 悬停 -> 重新识别 -> 下降 -> 闭合 -> 检测 -> 抬升 -> 右移。",
        "成功标志：日志出现 Grasp detected: gOBJ=2。",
        "失败标志：gOBJ=3 gPO=210 表示空抓，程序自动回退。",
        "每次失败回退后，重新摆好红块，再重复该命令。"
    ],
    7.2, 1.45, 5.1, 4.4, size=15
)

s = normal_slide("失败回退逻辑")
add_bullets(
    s,
    [
        "失败类型：红块不可见、目标不稳定、笛卡尔路径不完整、夹爪未检测到物体。",
        "回退动作 1：打开右夹爪，避免拖拽物体。",
        "回退动作 2：沿远离红块方向后撤 8 cm。",
        "回退动作 3：抬高 8 cm。",
        "回退动作 4：MoveIt 规划回到本次命令启动时的关节位。"
    ],
    0.85, 1.35, 6.0, 5.0, size=16
)
add_code(
    s,
    """典型失败日志：

No object detected after close:
  gOBJ=3 gPO=210

Clearing grasp area before return:
  retreat 0.080m then lift 0.080m

Returned to start joint position
after failed grasp attempt.""",
    7.15, 1.35, 5.2, 4.8, size=13
)

s = normal_slide("今日试错记录")
add_bullets(
    s,
    [
        "确认了 Ubuntu 包更新不是主要问题，关键是 ROS/RTDE 残留进程和 External Control 状态。",
        "修复 RealSense aligned depth 启动参数，RViz 可显示红块 marker/cloud 和 MoveIt 轨迹。",
        "发现夹爪串口与历史文档相反：/dev/ttyUSB1 控制右臂夹爪。",
        "发现 ROI 下边界过小导致近距离红块识别失败，已改为 roi_y_max=720。",
        "多次真实试错均能安全回退，当前仍需继续修正抓取中心偏差。"
    ],
    0.8, 1.25, 11.7, 5.3, size=16
)

s = normal_slide("后续调参规则")
add_bullets(
    s,
    [
        "只改一个参数，一次试一次，避免无法判断误差来源。",
        "空抓且未碰到物体：继续减小 tool_to_grasp_center 或微调 target_offset。",
        "悬停后看不到红块：增大 pre_grasp_clearance 或重新摆正红块。",
        "笛卡尔路径不完整：撤销刚才横向偏置，避免强行下降。",
        "高度偏差明显：target_offset.z 每次只改 1 cm。"
    ],
    0.85, 1.35, 6.0, 5.0, size=16
)
add_image_fit(s, IMG_SIDE, 7.15, 1.35, 5.2, 4.8)

s = normal_slide("明天演示清单")
add_bullets(
    s,
    [
        "现场急停人员就位；右臂示教器运行 External Control。",
        "先确认右夹爪串口：right_gripper_device:=/dev/ttyUSB1。",
        "先跑 readiness，再跑 execute:=false，在 RViz 确认轨迹。",
        "真实试错时每次从初始位开始，失败后等待自动回退完成。",
        "出现 Grasp detected: gOBJ=2 后暂停，保留成功姿态用于汇报展示。"
    ],
    0.85, 1.35, 11.5, 5.0, size=18
)

prs.save(OUT)
print(OUT)
