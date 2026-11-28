from PIL import Image, ImageChops
import os

build = r"D:\10230\桌面\diabetes-assistant\ppt-build"

def autocrop(path, pad=24):
    im = Image.open(path).convert("RGB")
    # 以白色为背景做差
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(im.width, r + pad)
        b = min(im.height, b + pad)
        im = im.crop((l, t, r, b))
    im.save(path, "PNG")
    print(f"{os.path.basename(path)}: {im.size}")

for name in ["flow.png", "module.png", "er.png"]:
    autocrop(os.path.join(build, name))
