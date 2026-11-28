# -*- coding: utf-8 -*-
import re
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

md = r"D:\10230\桌面\diabetes-assistant\答辩讲稿.md"
out = r"D:\10230\桌面\diabetes-assistant\答辩讲稿.docx"

doc = Document()
# 默认字体
style = doc.styles['Normal']
style.font.name = '微软雅黑'
style.font.size = Pt(11)

def add_runs_with_bold(paragraph, text):
    # 处理 **bold**
    parts = re.split(r'(\*\*[^*]+\*\*)', text)
    for p in parts:
        if p.startswith('**') and p.endswith('**'):
            r = paragraph.add_run(p[2:-2])
            r.bold = True
        else:
            paragraph.add_run(p)

with open(md, encoding='utf-8') as f:
    lines = f.readlines()

for line in lines:
    line = line.rstrip('\n')
    if not line.strip():
        continue
    if line.startswith('# '):
        h = doc.add_heading(line[2:], level=0)
    elif line.startswith('## '):
        doc.add_heading(line[3:], level=1)
    elif line.startswith('### '):
        doc.add_heading(line[4:], level=2)
    elif line.startswith('---'):
        continue
    elif line.startswith('> '):
        p = doc.add_paragraph()
        r = p.add_run(line[2:])
        r.italic = True
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    else:
        p = doc.add_paragraph()
        add_runs_with_bold(p, line)

doc.save(out)
print("saved:", out)
