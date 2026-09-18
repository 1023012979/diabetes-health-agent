import os

base = r'D:\10230\桌面\diabetes-assistant'

# 所有需要添加config.js的页面
pages = [
    'index.html',
    'login.html',
    'main/main.html',
    'main/article.html',
    'main/diabetes.html',
    'scheme/scheme.html',
    'lifeadvice/lifeadvice.html',
    'ai/aiStart.html',
    'mine/mine.html',
    'userinfo/userinfo.html',
    'userinfo/diabetesinfo.html',
    'userinfo/healthinfo.html',
    'userinfo/assessment.html',
]

for page in pages:
    filepath = os.path.join(base, page)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    if 'config.js' in content:
        print(f'[SKIP] {page} - already has config.js')
        continue

    # 计算config.js的相对路径
    depth = page.count('/')
    prefix = '../' * depth if depth > 0 else ''
    config_tag = f'<script src="{prefix}js/config.js"></script>\n    '

    # 在api.js之前插入config.js
    old = f'<script src="{prefix}js/api.js"></script>'
    if old in content:
        content = content.replace(old, config_tag + old, 1)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'[OK] {page} - added config.js')
    else:
        print(f'[WARN] {page} - api.js reference not found')
