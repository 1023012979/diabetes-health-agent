# -*- coding: utf-8 -*-
"""改 PPT：
1. 第4页 SQLite -> MySQL
2. 第6页 清空旧流程图，插入 flow.png
3. 第7页 替换占位图为 module.png
4. 第8页 替换占位图为 er.png
5. 第10页 SQLite -> MySQL
"""
from pptx import Presentation
from pptx.util import Inches, Emu
from PIL import Image
import copy, os

SRC = r"D:\10230\桌面\项目文档模板（学生用）\完成版\7.学生答辩PPT及总结模板\学生答辩PPT及总结模板\7.项目答辩PPT（糖尿病预治智能助手）.pptx"
OUT = r"D:\10230\桌面\diabetes-assistant\糖尿病预治智能助手-答辩PPT-修改版.pptx"
BUILD = r"D:\10230\桌面\diabetes-assistant\ppt-build"

prs = Presentation(SRC)

def replace_text_in_shape(shape, old, new):
    if not shape.has_text_frame:
        return 0
    cnt = 0
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            if old in run.text:
                run.text = run.text.replace(old, new)
                cnt += 1
    return cnt

# ---------- 1. 第4页 & 第10页：SQLite -> MySQL ----------
fixed = 0
for slide_idx in [3, 9]:  # 0-based
    slide = prs.slides[slide_idx]
    for shape in slide.shapes:
        fixed += replace_text_in_shape(shape, "SQLite", "MySQL 8")
        # 同时把 SQLite 的描述也顺手改
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if "轻量级嵌入式数据库" in run.text:
                        run.text = run.text.replace(
                            "轻量级嵌入式数据库，存储用户、健康与打卡数据",
                            "关系型数据库，存储用户、健康档案、打卡、方案与对话数据"
                        )
print(f"[text] replaced SQLite->MySQL in {fixed} runs")

# ---------- 2. 第6页：清空旧流程图 shape，插入 flow.png ----------
slide6 = prs.slides[5]
keep_names_6 = {"AutoShape 2", "AutoShape 22"}  # 背景 + "流程图"标题
to_remove = []
for sh in slide6.shapes:
    if sh.name not in keep_names_6:
        to_remove.append(sh)
for sh in to_remove:
    sh._element.getparent().remove(sh._element)
print(f"[slide6] removed {len(to_remove)} old flowchart shapes")

# 插入 flow.png，按高度填满内容区
flow_path = os.path.join(BUILD, "flow.png")
iw, ih = Image.open(flow_path).size
ratio = iw / ih  # ~1.30
# 可用内容区：left 0.4, top 1.05, 宽 12.5, 高 6.2
max_w, max_h = 12.5, 6.2
if max_w / ratio <= max_h:
    w = max_w
    h = w / ratio
else:
    h = max_h
    w = h * ratio
left = (13.33 - w) / 2
top = 1.05 + (max_h - h) / 2
slide6.shapes.add_picture(flow_path, Inches(left), Inches(top), Inches(w), Inches(h))
print(f"[slide6] inserted flow.png at ({left:.2f},{top:.2f}) size {w:.2f}x{h:.2f}")

# ---------- 3. 第7页：替换 Picture 12 -> module.png ----------
slide7 = prs.slides[6]
module_path = os.path.join(BUILD, "module.png")
iw, ih = Image.open(module_path).size
ratio = iw / ih  # ~2.04
# 找旧图片删掉
for sh in list(slide7.shapes):
    if sh.shape_type == 13:  # PICTURE
        sh._element.getparent().remove(sh._element)
# 插入新图，内容区 top=1.1, height=5.9
h = 5.9
w = h * ratio
left = (13.33 - w) / 2
slide7.shapes.add_picture(module_path, Inches(left), Inches(1.15), Inches(w), Inches(h))
print(f"[slide7] inserted module.png at ({left:.2f},1.15) size {w:.2f}x{h:.2f}")

# ---------- 4. 第8页：替换 Picture 4 -> er.png ----------
slide8 = prs.slides[7]
er_path = os.path.join(BUILD, "er.png")
iw, ih = Image.open(er_path).size
ratio = iw / ih  # ~1.68
for sh in list(slide8.shapes):
    if sh.shape_type == 13:
        sh._element.getparent().remove(sh._element)
h = 6.5
w = h * ratio
left = (13.33 - w) / 2
slide8.shapes.add_picture(er_path, Inches(left), Inches(0.85), Inches(w), Inches(h))
print(f"[slide8] inserted er.png at ({left:.2f},0.85) size {w:.2f}x{h:.2f}")

prs.save(OUT)
print(f"\n[done] saved -> {OUT}")
print(f"file size: {os.path.getsize(OUT)} bytes")
