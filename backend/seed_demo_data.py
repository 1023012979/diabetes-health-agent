# -*- coding: utf-8 -*-
"""
演示数据生成脚本（可重复运行）
生成模拟用户、健康档案、打卡记录和方案，用于数据统计看板展示。

用法：
    python seed_demo_data.py            # 生成/刷新演示数据
    python seed_demo_data.py --clear    # 删除全部演示数据

演示数据用户名统一以 demo_ 开头，方便识别和清理。
"""
import sys
import os
import json
import random
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import database

random.seed(20260918)

PREFIX = 'demo_'
TOTAL_USERS = 50          # 模拟用户数
PROFILE_RATE = 0.9        # 有健康档案的比例
PLAN_RATE = 0.35          # 有方案的比例
CHECKIN_DAYS = 21         # 打卡覆盖最近多少天


def clear_demo():
    conn = database.get_conn()
    c = conn.cursor()
    for t in ('chat_records', 'checkins', 'health_profiles', 'plans'):
        c.execute(f"DELETE FROM {t} WHERE username LIKE '{PREFIX}%'")
    c.execute(f"DELETE FROM users WHERE username LIKE '{PREFIX}%'")
    conn.commit()
    conn.close()
    print('已删除全部演示数据')


def seed():
    conn = database.get_conn()
    c = conn.cursor()

    # ---------- 1. 模拟用户（近 30 天注册） ----------
    users = []
    for i in range(TOTAL_USERS):
        reg_offset = random.choices(
            list(range(30)),
            weights=[3, 3, 3, 4, 4, 4, 5, 5, 4, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2,
                     2, 2, 2, 2, 1, 1, 1, 1, 1, 1],  # 近期注册略多
            k=1,
        )[0]
        reg_day = (date.today() - timedelta(days=reg_offset)).isoformat()
        username = f'{PREFIX}{i + 1:02d}'
        users.append((username, reg_day))
        c.execute(
            "INSERT INTO users (username, password, role, created_at) VALUES (%s, %s, %s, %s)",
            (username, database.hash_password('demo123456'), 'user', f'{reg_day} {random.randint(8, 22):02d}:{random.randint(0, 59):02d}:00')
        )

    # ---------- 2. 健康档案 + 风险评估 ----------
    risk_scores = {
        '低风险': (0, 14),
        '中风险': (15, 24),
        '高风险': (25, 45),
    }
    for username, _ in users:
        if random.random() > PROFILE_RATE:
            continue
        gender = random.choice(['male', 'female'])
        age = random.randint(22, 72)
        bmi = round(random.uniform(17.5, 33.0), 1)
        height = round(random.uniform(155, 185), 1)
        weight = round(bmi * (height / 100) ** 2, 1)
        waistline = random.randint(62, 108)
        systolic = random.randint(100, 168)
        family_history = random.choices(['yes', 'no'], weights=[0.25, 0.75], k=1)[0]
        risk_level = random.choices(
            ['高风险', '中风险', '低风险'], weights=[0.15, 0.25, 0.60], k=1
        )[0]
        score = random.randint(*risk_scores[risk_level])
        c.execute('''
            INSERT INTO health_profiles
            (username, age, gender, height, weight, waistline, systolic_pressure,
             family_history, has_diabetes, diabetes_type, assessment_score,
             risk_level, risk_desc, advice, bmi)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            username, age, gender, height, weight, waistline, systolic,
            family_history, 'no', None, score, risk_level,
            {'高风险': '您的糖尿病风险评分较高，建议尽快到医院进行进一步检查。',
             '中风险': '您的糖尿病风险评分中等，需要注意生活方式的调整。',
             '低风险': '您的糖尿病风险评分较低，继续保持健康的生活方式。'}[risk_level],
            '1. 控制饮食\n2. 规律运动\n3. 定期监测血糖', bmi,
        ))

    # ---------- 3. 打卡记录（近 CHECKIN_DAYS 天） ----------
    checkin_types = ['diet', 'exercise', 'medicine', 'monitor', 'sleep', 'water']
    for d in range(CHECKIN_DAYS):
        day = (date.today() - timedelta(days=CHECKIN_DAYS - 1 - d)).isoformat()
        daily_count = random.randint(6, 18)   # 每天 6~18 次打卡
        for _ in range(daily_count):
            username = random.choice(users)[0]
            t = random.choice(checkin_types)
            c.execute(
                "INSERT IGNORE INTO checkins (username, date, type) VALUES (%s, %s, %s)",
                (username, day, t)
            )

    # ---------- 4. 方案 ----------
    demo_plan = {
        'diet': [{'meal': '早餐', 'food': '全麦面包2片 + 煮鸡蛋1个 + 无糖豆浆250ml', 'calories': '约350千卡'},
                 {'meal': '午餐', 'food': '糙米饭1碗 + 清蒸鱼100g + 炒时蔬200g', 'calories': '约550千卡'},
                 {'meal': '晚餐', 'food': '杂粮粥1碗 + 鸡胸肉80g + 蒜蓉西兰花200g', 'calories': '约400千卡'}],
        'exercise': [{'day': '周一', 'type': '快走', 'duration': '40分钟', 'intensity': '中等'},
                     {'day': '周三', 'type': '游泳', 'duration': '30分钟', 'intensity': '中等'},
                     {'day': '周五', 'type': '骑自行车', 'duration': '40分钟', 'intensity': '中等'}],
        'tips': ['控制每日总热量摄入', '选择低升糖指数食物', '规律运动，每周至少150分钟'],
    }
    for username, _ in users:
        if random.random() <= PLAN_RATE:
            c.execute(
                "INSERT INTO plans (username, plan_type, content) VALUES (%s, %s, %s)",
                (username, 'daily', json.dumps(demo_plan, ensure_ascii=False))
            )

    conn.commit()
    conn.close()
    print(f'演示数据生成完成：{TOTAL_USERS} 个用户，'
          f'{round(TOTAL_USERS * PROFILE_RATE)} 份健康档案，'
          f'{CHECKIN_DAYS} 天打卡记录')


if __name__ == '__main__':
    if '--clear' in sys.argv:
        clear_demo()
    else:
        # 先清理旧演示数据，保证可重复运行
        clear_demo()
        seed()
