#!/usr/bin/env python3
from pathlib import Path
from textwrap import dedent

from PIL import Image, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path("/home/gzu/gzu_ws")
ASSET_DIR = ROOT / "docs" / "ppt_assets"
OUT = ROOT / "docs" / "ur3_visual_grasp_mechanical_report.pptx"

IMG_AI_COVER = ASSET_DIR / "ai_dual_ur3_visual_grasp_cover.png"
IMG_PLATFORM = ROOT / "red_grasp" / "dual_arm_robot.jpg"
IMG_SCENE = ROOT / "7615acf042ca3f058822cb51259317eb.jpg"
IMG_GRIPPER_TOP = ROOT / "25ed93bea61b86b6624239b7ea1e1732.jpg"
IMG_ARUCO = ROOT / "red_grasp" / "ArUco.jpg"
IMG_MARKER = ROOT / "red_grasp" / "ArUco_ROS_ID100_12cm.png"

ASSET_DIR.mkdir(parents=True, exist_ok=True)


def prepare_images():
    """Create presentation-friendly derived images without touching originals."""
    prepared = {}
    resample = getattr(Image, "Resampling", Image).LANCZOS

    def fit_canvas(src, name, size=(1600, 900), bg=(248, 250, 252)):
        dst = ASSET_DIR / name
        if dst.exists():
            prepared[name] = dst
            return dst
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail(size, resample)
            canvas = Image.new("RGB", size, bg)
            x = (size[0] - im.width) // 2
            y = (size[1] - im.height) // 2
            canvas.paste(im, (x, y))
            canvas.save(dst, quality=95)
        prepared[name] = dst
        return dst

    def dark_cover(src, name, size=(1600, 900)):
        dst = ASSET_DIR / name
        if dst.exists():
            prepared[name] = dst
            return dst
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im = ImageOps.fit(im, size, method=resample, centering=(0.50, 0.50))
            px = im.load()
            width, height = im.size
            for yy in range(height):
                for xx in range(width):
                    r, g, b = px[xx, yy]
                    left_dark = 0.30 + 0.32 * (xx / max(1, width - 1))
                    bottom_dark = 0.92 - 0.16 * (yy / max(1, height - 1))
                    factor = max(0.18, min(0.72, left_dark * bottom_dark))
                    px[xx, yy] = (int(r * factor), int(g * factor), int(b * factor))
            im.save(dst, quality=95)
        prepared[name] = dst
        return dst

    dark_cover(IMG_AI_COVER, "ai_cover_dark_16x9.jpg")
    fit_canvas(IMG_GRIPPER_TOP, "gripper_top_16x9.jpg")
    fit_canvas(IMG_ARUCO, "aruco_board_16x9.jpg")
    return prepared


PREPARED = prepare_images()

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

NAVY = RGBColor(20, 43, 67)
INK = RGBColor(31, 41, 55)
MUTED = RGBColor(93, 103, 115)
LIGHT_BG = RGBColor(246, 248, 251)
PANEL = RGBColor(255, 255, 255)
LINE = RGBColor(213, 219, 228)
RED = RGBColor(190, 42, 42)
BLUE = RGBColor(33, 106, 168)
TEAL = RGBColor(33, 139, 125)
AMBER = RGBColor(180, 121, 36)
DARK = RGBColor(24, 31, 39)


def rgb_tuple(color):
    return (color[0], color[1], color[2])


def set_bg(slide, color=LIGHT_BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def add_textbox(slide, text, x, y, w, h, size=16, color=INK, bold=False,
                align=PP_ALIGN.LEFT, font="Microsoft YaHei", valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.alignment = align
    return box


def add_title(slide, title, subtitle=None):
    add_textbox(slide, title, 0.55, 0.30, 12.2, 0.46, size=25, color=NAVY, bold=True)
    if subtitle:
        add_textbox(slide, subtitle, 0.58, 0.82, 12.0, 0.30, size=10.5, color=MUTED)
    line = slide.shapes.add_shape(1, Inches(0.55), Inches(1.12), Inches(12.2), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()


def add_footer(slide, idx):
    add_textbox(
        slide,
        f"双臂 UR3 视觉抓取实验汇报 | 2026-06-01 | {idx:02d}",
        0.58,
        7.15,
        12.2,
        0.20,
        size=8.5,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def blank_slide(title=None, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    if title:
        add_title(slide, title, subtitle)
        add_footer(slide, len(prs.slides))
    return slide


def add_rect(slide, x, y, w, h, fill=PANEL, line=LINE, radius=False):
    shape_type = 5 if radius else 1
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    return shp


def add_label(slide, text, x, y, w, color=BLUE):
    box = slide.shapes.add_shape(5, Inches(x), Inches(y), Inches(w), Inches(0.28))
    box.fill.solid()
    box.fill.fore_color.rgb = color
    box.line.fill.background()
    add_textbox(slide, text, x + 0.10, y + 0.045, w - 0.20, 0.16, size=8.5, color=RGBColor(255, 255, 255), bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_bullets(slide, items, x, y, w, h, size=15, color=INK, bullet=False, gap=5):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(gap)
        if bullet:
            p.text = "• " + item
    return box


def add_numbered(slide, items, x, y, w, h, size=14):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, item in enumerate(items, 1):
        p = tf.paragraphs[0] if i == 1 else tf.add_paragraph()
        p.text = f"{i}. {item}"
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(size)
        p.font.color.rgb = INK
        p.space_after = Pt(4)
    return box


def add_card(slide, title, body, x, y, w, h, accent=BLUE):
    add_rect(slide, x, y, w, h, fill=PANEL, line=LINE)
    bar = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(0.07), Inches(h))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    add_textbox(slide, title, x + 0.22, y + 0.16, w - 0.34, 0.30, size=13.5, color=NAVY, bold=True)
    add_textbox(slide, body, x + 0.22, y + 0.54, w - 0.34, h - 0.66, size=10.6, color=INK)


def add_code(slide, text, x, y, w, h, size=10.5):
    add_rect(slide, x, y, w, h, fill=DARK, line=DARK)
    box = slide.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.12), Inches(w - 0.32), Inches(h - 0.24))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = dedent(text).strip()
    p.font.name = "Consolas"
    p.font.size = Pt(size)
    p.font.color.rgb = RGBColor(235, 240, 245)
    return box


def add_image_cover(slide, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    box_ratio = w / h
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        crop = (1 - box_ratio / img_ratio) / 2
        pic.crop_left = crop
        pic.crop_right = crop
    else:
        crop = (1 - img_ratio / box_ratio) / 2
        pic.crop_top = crop
        pic.crop_bottom = crop
    return pic


def add_image_fit(slide, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    box_ratio = w / h
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        dw = w
        dh = w / img_ratio
        dx = 0
        dy = (h - dh) / 2
    else:
        dh = h
        dw = h * img_ratio
        dx = (w - dw) / 2
        dy = 0
    return slide.shapes.add_picture(str(path), Inches(x + dx), Inches(y + dy), width=Inches(dw), height=Inches(dh))


def add_arrow(slide, x1, y1, x2, y2, color=BLUE, width=2.0):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(width)
    line.line.end_arrowhead = True
    return line


def add_table_like(slide, rows, x, y, w, row_h, col_ws, header_fill=NAVY):
    cur_y = y
    for r, row in enumerate(rows):
        cur_x = x
        fill = header_fill if r == 0 else PANEL
        txt_color = RGBColor(255, 255, 255) if r == 0 else INK
        bold = r == 0
        for c, cell in enumerate(row):
            add_rect(slide, cur_x, cur_y, col_ws[c], row_h, fill=fill, line=LINE)
            add_textbox(slide, cell, cur_x + 0.08, cur_y + 0.07, col_ws[c] - 0.16, row_h - 0.10, size=9.6, color=txt_color, bold=bold, valign=MSO_ANCHOR.MIDDLE)
            cur_x += col_ws[c]
        cur_y += row_h


def slide_cover():
    slide = blank_slide()
    add_image_cover(slide, PREPARED["ai_cover_dark_16x9.jpg"], 0, 0, 13.333, 7.5)
    add_textbox(slide, "双臂 UR3 视觉抓取实验汇报", 0.70, 4.62, 11.6, 0.62, size=31, color=RGBColor(255, 255, 255), bold=True)
    add_textbox(slide, "RealSense 固定相机 · EasyHandEye 标定 · MoveIt 规划 · Robotiq 2F 实机抓取", 0.74, 5.30, 11.3, 0.34, size=14.5, color=RGBColor(233, 238, 245))
    add_textbox(slide, "2026-06-01  |  机械臂视觉伺服与实机试错记录", 0.76, 5.85, 10.5, 0.26, size=10.8, color=RGBColor(210, 218, 229))
    add_textbox(slide, "AI 技术示意图，实验页使用现场照片", 10.20, 7.12, 2.45, 0.18, size=7.5, color=RGBColor(199, 207, 218), align=PP_ALIGN.RIGHT)


def slide_outline():
    slide = blank_slide("汇报结构", "围绕“系统搭建 - 标定 - 抓取 - 问题闭环”的工程路线展开")
    items = [
        ("01", "实验目标", "右臂对固定相机视野内红色物块完成真实抓取。"),
        ("02", "系统组成", "双 UR3、固定 RealSense、Robotiq 2F、ROS/MoveIt。"),
        ("03", "手眼标定", "左右臂 eye-on-base 标定入口与验证方式。"),
        ("04", "视觉抓取", "红块识别、坐标转换、路径规划、夹持检测。"),
        ("05", "试错结果", "今日参数、失败模式、安全回退、后续计划。"),
    ]
    for i, (num, title, body) in enumerate(items):
        y = 1.45 + i * 0.94
        add_rect(slide, 0.85, y, 0.58, 0.48, fill=NAVY, line=NAVY)
        add_textbox(slide, num, 0.85, y + 0.09, 0.58, 0.16, size=12, color=RGBColor(255, 255, 255), bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, title, 1.65, y - 0.01, 2.0, 0.30, size=15, color=NAVY, bold=True)
        add_textbox(slide, body, 3.30, y + 0.02, 8.8, 0.28, size=13.5, color=INK)


def slide_platform():
    slide = blank_slide("实验平台与硬件构型", "现场照片：双臂 UR3、固定深度相机、末端夹爪与绿色工作区")
    add_image_cover(slide, IMG_PLATFORM, 0.65, 1.35, 7.1, 5.25)
    add_label(slide, "现场实验平台", 0.85, 1.54, 1.35, BLUE)
    add_card(slide, "机械结构", "双 UR3 协作臂固定在中央支架，左右臂共享 base 坐标系；右臂作为当前抓取执行臂。", 8.05, 1.36, 4.55, 1.10, BLUE)
    add_card(slide, "感知配置", "RealSense 固定在工作区上方，属于 eye-on-base；彩色图与对齐深度图用于红块三维定位。", 8.05, 2.68, 4.55, 1.10, TEAL)
    add_card(slide, "执行末端", "右臂末端使用 Robotiq 2F parallel gripper，闭合后通过 gOBJ 状态判断是否夹到物体。", 8.05, 4.00, 4.55, 1.10, AMBER)
    add_card(slide, "安全设计", "真实运动前检查 External Control、MoveIt 控制器、TF、红块坐标和夹爪状态。", 8.05, 5.32, 4.55, 1.10, RED)


def slide_workflow():
    slide = blank_slide("总体技术路线", "从相机观测到真实抓取执行的闭环")
    steps = [
        ("图像/深度", "RealSense\ncolor + aligned depth", TEAL),
        ("目标检测", "HSV + ROI\n红块轮廓/深度过滤", RED),
        ("坐标转换", "camera optical\n→ base", BLUE),
        ("运动规划", "MoveIt right_arm\npre-grasp / grasp", AMBER),
        ("夹持判断", "Robotiq gOBJ\n成功/失败分支", NAVY),
    ]
    x0, y, w, h, gap = 0.72, 2.20, 2.05, 1.18, 0.36
    for i, (title, body, color) in enumerate(steps):
        x = x0 + i * (w + gap)
        add_rect(slide, x, y, w, h, fill=PANEL, line=LINE)
        add_label(slide, title, x + 0.18, y + 0.16, w - 0.36, color)
        add_textbox(slide, body, x + 0.18, y + 0.54, w - 0.36, 0.42, size=10.2, color=INK, align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            add_arrow(slide, x + w + 0.05, y + 0.58, x + w + gap - 0.06, y + 0.58, color=MUTED, width=1.6)
    add_bullets(
        slide,
        [
            "核心思想：固定相机先获得红块在 camera_color_optical_frame 下的位置，再通过手眼标定变换到机器人 base。",
            "路径策略：先到悬停点，靠近物体段使用笛卡尔路径，夹持成功后只做小幅抬升和右移。",
            "保护策略：视觉、规划、夹持任一环节失败，脚本打开夹爪并自动回退。"
        ],
        1.05, 4.30, 11.2, 1.65, size=14.2, bullet=True
    )


def slide_handeye():
    slide = blank_slide("左右臂手眼标定", "固定相机 eye-on-base；左右臂分别保存标定结果")
    add_image_fit(slide, PREPARED["aruco_board_16x9.jpg"], 0.70, 1.45, 4.55, 3.35)
    add_label(slide, "ArUco 标定板实物", 0.90, 1.62, 1.55, TEAL)
    rows = [
        ("对象", "启动入口", "保存结果"),
        ("左臂", "roslaunch dual_arm_tasks calibrate_left_arm_camera.launch", "~/.ros/easy_handeye/ur3_left_realsense_handeyecalibration_eye_on_base.yaml"),
        ("右臂", "roslaunch dual_arm_tasks calibrate_right_arm_camera.launch", "~/.ros/easy_handeye/ur3_right_realsense_handeyecalibration_eye_on_base.yaml"),
    ]
    add_table_like(slide, rows, 5.55, 1.50, 6.95, 0.62, [1.0, 3.0, 2.95])
    add_card(slide, "标定约束", "DICT_4X4_250，ID=100，黑色方块边长 0.12 m；标定板固定在末端外壳，不贴在活动手指。", 5.55, 3.72, 6.95, 0.95, BLUE)
    add_card(slide, "采样原则", "freehand_robot_movement=true；至少 12 个姿态，推荐约 20 个；覆盖上下、左右、远近和不同旋转角。", 5.55, 4.88, 6.95, 0.95, TEAL)
    add_code(
        slide,
        """
        rosrun tf tf_echo camera_color_optical_frame camera_marker
        rosrun tf tf_echo base right_arm_tool0
        roslaunch dual_arm_tasks publish_right_arm_camera_tf.launch
        """,
        0.72, 5.08, 4.55, 1.25, size=9.7
    )


def slide_visual():
    slide = blank_slide("红色物块视觉定位", "HSV/ROI/深度联合约束，避免把背景或噪声当作抓取目标")
    add_image_cover(slide, IMG_SCENE, 0.65, 1.36, 5.5, 4.45)
    add_label(slide, "现场相机/红块工作区", 0.88, 1.55, 1.75, RED)
    add_code(
        slide,
        """
        red_low_1:  [0, 100, 50]
        red_high_1: [12, 255, 255]
        red_low_2:  [168, 100, 50]
        red_high_2: [180, 255, 255]

        use_roi: true
        roi_x_min: 520
        roi_y_min: 250
        roi_x_max: 980
        roi_y_max: 720
        """,
        6.45, 1.42, 3.15, 3.20, size=9.6
    )
    add_card(slide, "今日关键修正", "红块靠近后进入图像底部，旧 roi_y_max=680 会切掉目标下半部分；今天改为 720。", 9.85, 1.42, 2.65, 1.20, RED)
    add_card(slide, "稳定性过滤", "加入面积、宽高、填充率、深度样本数、base 坐标范围和点云尺寸过滤。", 9.85, 2.92, 2.65, 1.20, BLUE)
    add_card(slide, "输出话题", "/red_object/point_camera → /red_object/point_base；RViz marker/cloud 用于现场检查。", 9.85, 4.42, 2.65, 1.20, TEAL)
    add_textbox(slide, "图注：现场实验照片用于展示相机视野与红块摆放状态。", 0.72, 5.93, 5.4, 0.22, size=8.8, color=MUTED)


def slide_motion():
    slide = blank_slide("抓取运动规划与执行逻辑", "右臂单臂执行：pre-grasp → grasp → lift → shift-right")
    add_image_fit(slide, PREPARED["gripper_top_16x9.jpg"], 0.65, 1.36, 5.10, 4.25)
    add_label(slide, "右臂末端与红块相对位置", 0.85, 1.55, 2.00, RED)
    y = 1.56
    sequence = [
        ("pre_grasp", "到达物块前方悬停点，避免直接接触"),
        ("grasp", "笛卡尔直线下降/靠近目标"),
        ("close", "右夹爪闭合，读取 gOBJ/gPO"),
        ("lift", "夹持成功后抬升 30 mm"),
        ("shift_right", "向右臂侧小幅平移 20 mm"),
    ]
    for i, (title, body) in enumerate(sequence):
        yy = y + i * 0.78
        add_rect(slide, 6.20, yy, 1.55, 0.48, fill=NAVY if i == 0 else PANEL, line=LINE)
        add_textbox(slide, title, 6.28, yy + 0.11, 1.40, 0.14, size=9.8, color=RGBColor(255, 255, 255) if i == 0 else NAVY, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, body, 8.05, yy + 0.08, 4.1, 0.22, size=12.2, color=INK)
        if i < len(sequence) - 1:
            add_arrow(slide, 6.98, yy + 0.50, 6.98, yy + 0.73, color=MUTED, width=1.3)
    add_code(
        slide,
        """
        roslaunch dual_arm_tasks right_arm_visual_pick.launch \
          phase:=full execute:=true yes:=true
        """,
        6.20, 5.70, 5.9, 0.62, size=9.5
    )


def slide_commands():
    slide = blank_slide("实机启动命令：分终端执行", "先 driver，后系统管线，再 readiness，最后只规划/真实执行")
    add_code(
        slide,
        """
        # 终端 1：右臂 driver
        roslaunch ur_robot_driver ur3_dual_bringup.launch
          start_left_arm:=false
          start_right_arm:=true

        # 示教器：运行右臂 External Control
        rostopic echo -n 1
          /right_arm/ur_hardware_interface/robot_program_running
        """,
        0.70, 1.35, 5.95, 2.10, size=8.9
    )
    add_code(
        slide,
        """
        # 终端 2：相机 + MoveIt + RViz + 右夹爪
        roslaunch dual_arm_tasks right_arm_pick_system.launch
          start_robot:=false
          start_left_arm:=false
          start_gripper:=true
          activate_gripper:=true
          right_gripper_device:=/dev/ttyUSB1
          start_rviz:=true
          moveit_controller_manager:=simple_right
        """,
        6.90, 1.35, 5.75, 2.55, size=8.45
    )
    add_code(
        slide,
        """
        # 终端 3：readiness
        roslaunch dual_arm_tasks right_arm_pick_readiness.launch
          timeout:=10

        # 终端 4：只规划
        roslaunch dual_arm_tasks right_arm_visual_pick.launch
          phase:=full execute:=false
        """,
        0.70, 4.02, 5.95, 1.50, size=8.9
    )
    add_card(slide, "串口结论", "今天现场实测：/dev/ttyUSB1 控制右臂夹爪，/dev/ttyUSB0 控制左臂夹爪。每次开机建议重新确认。", 6.90, 4.22, 5.75, 1.05, RED)
    add_card(slide, "真实执行原则", "readiness 无 [FAIL]，RViz 轨迹安全，急停人员就位，再运行 execute:=true。", 6.90, 5.42, 5.75, 1.00, BLUE)


def slide_readiness():
    slide = blank_slide("Readiness 检查项", "把真实执行前的隐患变成可观察的 OK/FAIL")
    rows = [
        ("检查项", "作用", "异常处理"),
        ("TF base ← right_arm_tool0", "右臂状态与 URDF 连通", "检查 driver / joint_states"),
        ("TF base ← camera_color_optical_frame", "手眼标定 TF 已发布", "检查标定 YAML / publish_right_arm_camera_tf"),
        ("/red_object/point_base", "红块已经在 base 坐标系中", "检查光照、ROI、深度对齐"),
        ("External Control", "真实右臂可接收轨迹", "示教器运行 External Control"),
        ("Robotiq gACT/gFLT", "夹爪已激活且无故障", "检查串口、权限、重新激活"),
    ]
    add_table_like(slide, rows, 0.70, 1.35, 12.0, 0.68, [2.85, 4.15, 5.0])
    add_code(
        slide,
        """
        期望关键日志：
        [OK] TF base <- right_arm_tool0
        [OK] TF base <- camera_color_optical_frame
        [OK] red block base point x=... y=... z=...
        [OK] right UR External Control
        [OK] right gripper status gACT=1 gSTA=3 gFLT=0
        """,
        1.00, 5.70, 11.35, 0.78, size=8.4
    )


def slide_parameters():
    slide = blank_slide("今日试错参数", "围绕抓取中心偏差和视觉稳定性做小步调整")
    rows = [
        ("参数", "今日值", "机械意义", "调参建议"),
        ("tool_to_grasp_center", "0.050 m", "tool0 到估计抓取中心距离", "空抓但不碰物体时优先继续小步调整"),
        ("pre_grasp_clearance", "0.250 m", "悬停点到最终抓取点距离", "被夹爪遮挡时增大"),
        ("failure_retreat_distance", "0.080 m", "失败后远离目标的距离", "回退仍近时小幅增大"),
        ("failure_lift_distance", "0.080 m", "失败后抬高距离", "给回起点留出空间"),
        ("target_offset", "[0, 0, 0]", "base 坐标下视觉目标补偿", "每次只改一轴，1-3 cm"),
        ("roi_y_max", "720", "图像 ROI 下边界", "避免近距离红块被裁掉"),
    ]
    add_table_like(slide, rows, 0.55, 1.35, 12.25, 0.61, [2.55, 1.45, 3.15, 5.10])
    add_bullets(
        slide,
        [
            "调参纪律：每次只改一个参数，改完跑一次只规划或真实试错。",
            "当前最主要问题：夹爪实际抓取中心与视觉估计中心仍存在偏差。",
        ],
        0.75, 6.10, 11.9, 0.62, size=12.6, bullet=True, gap=2
    )


def slide_failure():
    slide = blank_slide("失败模式与自动回退", "今日已实现：失败不滞留在红块附近，而是安全撤离")
    add_card(slide, "失败触发", "红块不可见、目标不稳定、笛卡尔路径不完整、夹爪闭合后未检测到物体。", 0.75, 1.36, 3.65, 1.15, RED)
    add_card(slide, "回退动作", "打开夹爪 → 远离红块后撤 8 cm → 抬高 8 cm → 回到本次命令启动关节位。", 4.82, 1.36, 3.65, 1.15, BLUE)
    add_card(slide, "成功判据", "Robotiq 状态 gOBJ=2，表示闭合过程中检测到物体；之后才允许抬升和右移。", 8.90, 1.36, 3.65, 1.15, TEAL)
    add_code(
        slide,
        """
        典型空抓日志：
        No object detected after close: gOBJ=3 gPO=210

        含义：
        gOBJ=3  -> 夹爪闭合到目标位置
        gPO=210 -> 接近完全闭合
        结论：没有夹到红块，通常是抓取中心偏差
        """,
        0.85, 3.05, 5.65, 2.25, size=10.2
    )
    add_code(
        slide,
        """
        典型成功日志：
        Grasp detected: gOBJ=2 gPO=...

        后续动作：
        Planned Cartesian lift
        Planned Cartesian shift_right

        汇报建议：
        出现 gOBJ=2 后停止继续试错，保留成功姿态
        """,
        6.85, 3.05, 5.65, 2.25, size=10.2
    )


def slide_results():
    slide = blank_slide("今日进展与阶段性结论", "已打通真实系统链路，下一步集中修正抓取中心偏差")
    add_numbered(
        slide,
        [
            "PC 与真实右臂连接打通：UR driver、MoveIt 控制器、External Control 检查链路可运行。",
            "固定相机视觉管线打通：RealSense 对齐深度、红块检测、base 坐标转换、RViz 可视化。",
            "确认夹爪串口与历史文档相反：今天右夹爪使用 /dev/ttyUSB1。",
            "修正 ROI 下边界，解决红块靠近图像底部后的识别不稳定问题。",
            "实现失败自动回退，为多次真实试错提供安全闭环。",
            "待解决：视觉估计点与夹爪实际抓取中心仍需厘米级补偿。"
        ],
        0.85, 1.35, 6.1, 5.25, size=12.8
    )
    add_image_cover(slide, IMG_SCENE, 7.22, 1.38, 5.15, 2.50)
    add_image_cover(slide, IMG_GRIPPER_TOP, 7.22, 4.05, 5.15, 2.42)
    add_label(slide, "现场照片：视觉抓取试错", 7.42, 1.56, 2.10, RED)


def slide_next():
    slide = blank_slide("后续工作计划", "从“可运行”推进到“稳定抓取”")
    add_numbered(
        slide,
        [
            "重新确认左右臂手眼标定：采样姿态覆盖范围扩大，重点检查 base ← camera 的平移误差。",
            "建立抓取偏差记录表：每次记录红块视觉坐标、实际夹爪偏差方向、target_offset 调整值。",
            "分阶段实机执行：先 approach 悬停确认，再 grasp；完整 full 命令只用于安全稳定后的试错。",
            "改进目标估计：结合红块几何尺寸和顶面点云，减少单侧可见面导致的中心偏差。",
            "增加实验指标：识别成功率、规划成功率、夹持成功率、平均回退时间与最大偏差。",
        ],
        0.95, 1.40, 6.55, 4.85, size=14.0
    )
    add_rect(slide, 8.00, 1.55, 3.85, 3.85, fill=PANEL, line=LINE)
    add_textbox(slide, "明天演示检查清单", 8.28, 1.83, 3.3, 0.25, size=15, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_bullets(
        slide,
        [
            "急停人员就位",
            "External Control=True",
            "右夹爪 /dev/ttyUSB1",
            "readiness 无 [FAIL]",
            "RViz 轨迹无碰撞",
            "先 approach 后 grasp",
        ],
        8.35, 2.35, 3.15, 2.35, size=12.8, bullet=True, gap=5
    )


def slide_backup():
    slide = blank_slide("备份：关键命令速查", "现场汇报或复现实验时可直接照此执行")
    add_code(
        slide,
        """
        # 通用环境
        cd /home/gzu/gzu_ws
        source /home/gzu/anaconda3/etc/profile.d/conda.sh
        conda deactivate || true
        source devel/setup.bash

        # 网络检查
        ping -c 3 192.168.1.43
        ping -c 3 192.168.1.44

        # 串口检查
        ls -l /dev/ttyUSB* /dev/serial/by-id/
        """,
        0.70, 1.35, 5.95, 4.90, size=9.6
    )
    add_code(
        slide,
        """
        # 左臂手眼标定
        roslaunch dual_arm_tasks calibrate_left_arm_camera.launch
        roslaunch dual_arm_tasks publish_left_arm_camera_tf.launch

        # 右臂手眼标定
        roslaunch dual_arm_tasks calibrate_right_arm_camera.launch
        roslaunch dual_arm_tasks publish_right_arm_camera_tf.launch

        # 真实抓取完整试错
        roslaunch dual_arm_tasks right_arm_visual_pick.launch \
          phase:=full execute:=true yes:=true
        """,
        6.90, 1.35, 5.75, 4.90, size=9.6
    )


for builder in [
    slide_cover,
    slide_outline,
    slide_platform,
    slide_workflow,
    slide_handeye,
    slide_visual,
    slide_motion,
    slide_commands,
    slide_readiness,
    slide_parameters,
    slide_failure,
    slide_results,
    slide_next,
    slide_backup,
]:
    builder()

prs.save(OUT)
print(OUT)
