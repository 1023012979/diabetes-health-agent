"""
SQLite 数据库模块
用户、健康档案、打卡记录、对话记录
"""
import sqlite3
import os
import json
import hashlib
from datetime import datetime
from config import Config

DB_PATH = Config.DB_PATH


def hash_password(password, salt=None):
    """密码加密（SHA256 + 盐值）"""
    if salt is None:
        salt = Config.PASSWORD_SALT
    return hashlib.sha256((salt + password).encode('utf-8')).hexdigest()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # 启用外键约束
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_conn()
    c = conn.cursor()

    # 用户表
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 健康档案表
    c.execute('''
        CREATE TABLE IF NOT EXISTS health_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            height REAL,
            weight REAL,
            waistline REAL,
            systolic_pressure REAL,
            family_history TEXT,
            has_diabetes TEXT DEFAULT 'no',
            diabetes_type TEXT,
            assessment_score INTEGER,
            risk_level TEXT,
            risk_desc TEXT,
            advice TEXT,
            bmi REAL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(username)
        )
    ''')

    # 打卡记录表
    c.execute('''
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            status INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(username, date, type)
        )
    ''')

    # 对话记录表
    c.execute('''
        CREATE TABLE IF NOT EXISTS chat_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            chat_type TEXT DEFAULT 'ai',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 方案表
    c.execute('''
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            plan_type TEXT DEFAULT 'daily',
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()

    # 初始化演示账号（密码加密存储）
    c.execute("SELECT COUNT(*) as cnt FROM users WHERE username='user'")
    if c.fetchone()['cnt'] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('user', hash_password('user123'), 'user'))
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('admin', hash_password('admin123'), 'admin'))
        conn.commit()

    conn.close()


# ========== 用户相关 ==========
def register_user(username, password):
    try:
        conn = get_conn()
        c = conn.cursor()
        hashed_pwd = hash_password(password)
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_pwd))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def login_user(username, password):
    conn = get_conn()
    c = conn.cursor()
    hashed_pwd = hash_password(password)
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, hashed_pwd))
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None


def get_user(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None


# ========== 健康档案 ==========
def save_health_profile(username, profile):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        INSERT INTO health_profiles 
        (username, age, gender, height, weight, waistline, systolic_pressure, 
         family_history, has_diabetes, diabetes_type, assessment_score, 
         risk_level, risk_desc, advice, bmi)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(username) DO UPDATE SET
            age=excluded.age, gender=excluded.gender, height=excluded.height,
            weight=excluded.weight, waistline=excluded.waistline,
            systolic_pressure=excluded.systolic_pressure,
            family_history=excluded.family_history,
            has_diabetes=excluded.has_diabetes,
            diabetes_type=excluded.diabetes_type,
            assessment_score=excluded.assessment_score,
            risk_level=excluded.risk_level,
            risk_desc=excluded.risk_desc,
            advice=excluded.advice,
            bmi=excluded.bmi,
            updated_at=CURRENT_TIMESTAMP
    ''', (
        username, profile.get('age'), profile.get('gender'),
        profile.get('height'), profile.get('weight'),
        profile.get('waistline'), profile.get('systolicPressure'),
        profile.get('familyHistory'), profile.get('hasDiabetes', 'no'),
        profile.get('diabetesType'), profile.get('score'),
        profile.get('riskLevel'), profile.get('riskDesc'),
        profile.get('advice'), profile.get('bmi')
    ))
    conn.commit()
    conn.close()
    return True


def get_health_profile(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM health_profiles WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    return {
        'age': d['age'],
        'gender': d['gender'],
        'height': d['height'],
        'weight': d['weight'],
        'waistline': d['waistline'],
        'systolicPressure': d['systolic_pressure'],
        'familyHistory': d['family_history'],
        'hasDiabetes': d['has_diabetes'],
        'diabetesType': d['diabetes_type'],
        'assessment': {
            'score': d['assessment_score'],
            'riskLevel': d['risk_level'],
            'riskDesc': d['risk_desc'],
            'advice': d['advice']
        } if d['assessment_score'] is not None else None,
        'bmi': d['bmi']
    }


# ========== 打卡相关 ==========
def add_checkin(username, date, checkin_type):
    try:
        conn = get_conn()
        c = conn.cursor()
        c.execute("INSERT INTO checkins (username, date, type) VALUES (?, ?, ?)",
                  (username, date, checkin_type))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def cancel_checkin(username, date, checkin_type):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM checkins WHERE username=? AND date=? AND type=?",
              (username, date, checkin_type))
    conn.commit()
    affected = c.rowcount
    conn.close()
    return affected > 0


def get_checkins_by_date(username, date):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT type FROM checkins WHERE username=? AND date=?", (username, date))
    rows = c.fetchall()
    conn.close()
    return [r['type'] for r in rows]


def get_checkin_stats(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(DISTINCT date) as days, COUNT(*) as total FROM checkins WHERE username=?",
              (username,))
    row = c.fetchone()
    conn.close()
    return {'totalDays': row['days'] or 0, 'totalCheckins': row['total'] or 0}


def get_checkin_history(username, days=7):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT date, type FROM checkins 
        WHERE username=? AND date >= date('now', ?)
        ORDER BY date DESC
    ''', (username, f'-{days} days'))
    rows = c.fetchall()
    conn.close()
    result = {}
    for r in rows:
        if r['date'] not in result:
            result[r['date']] = []
        result[r['date']].append(r['type'])
    return result


# ========== 对话记录 ==========
def save_chat(username, role, content, chat_type='ai'):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO chat_records (username, role, content, chat_type) VALUES (?, ?, ?, ?)",
              (username, role, content, chat_type))
    conn.commit()
    conn.close()


def get_chat_history(username, chat_type='ai', limit=50):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT role, content, created_at FROM chat_records 
        WHERE username=? AND chat_type=? 
        ORDER BY id DESC LIMIT ?
    ''', (username, chat_type, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


def clear_chat_history(username, chat_type='ai'):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM chat_records WHERE username=? AND chat_type=?", (username, chat_type))
    conn.commit()
    conn.close()


# ========== 方案 ==========
def save_plan(username, content, plan_type='daily'):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO plans (username, plan_type, content) VALUES (?, ?, ?)",
              (username, plan_type, json.dumps(content, ensure_ascii=False)))
    conn.commit()
    conn.close()


def get_latest_plan(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT content, created_at FROM plans 
        WHERE username=? ORDER BY id DESC LIMIT 1
    ''', (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return {'content': json.loads(row['content']), 'createdAt': row['created_at']}
    return None
