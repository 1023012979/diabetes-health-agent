from pptx import Presentation
from pptx.util import Emu

src = r"D:\10230\桌面\项目文档模板（学生用）\完成版\7.学生答辩PPT及总结模板\学生答辩PPT及总结模板\7.项目答辩PPT（糖尿病预治智能助手）.pptx"
prs = Presentation(src)
print(f"Slide size: {prs.slide_width} x {prs.slide_height}  ({Emu(prs.slide_width).inches:.2f}in x {Emu(prs.slide_height).inches:.2f}in)")
print(f"Total slides: {len(prs.slides)}")
print()

for idx in [3, 5, 6, 7, 9]:  # 0-based: slide4,6,7,8,10
    slide = prs.slides[idx]
    print(f"===== Slide {idx+1} =====")
    for i, sh in enumerate(slide.shapes):
        txt = ""
        if sh.has_text_frame:
            txt = " | ".join(p.text for p in sh.text_frame.paragraphs if p.text)[:120]
        print(f"  [{i}] {sh.shape_type}, name='{sh.name}', pos=({Emu(sh.left).inches:.2f},{Emu(sh.top).inches:.2f}), size=({Emu(sh.width).inches:.2f}x{Emu(sh.height).inches:.2f})  text='{txt}'")
    print()
