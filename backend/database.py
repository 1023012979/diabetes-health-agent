"""
MySQL 数据库模块
用户、健康档案、打卡记录、对话记录
"""
import pymysql
from pymysql.cursors import DictCursor
from pymysql.err import IntegrityError, OperationalError
import json
import hashlib
from datetime import datetime, date, timedelta
from config import Config


def hash_password(password, salt=None):
    """密码加密（SHA256 + 盐值）"""
    if salt is None:
        salt = Config.PASSWORD_SALT
    return hashlib.sha256((salt + password).encode('utf-8')).hexdigest()


def _connect(db=None):
    """建立 MySQL 连接，默认使用配置中的数据库"""
    return pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=db or Config.MYSQL_DB,
        charset='utf8mb4',
        cursorclass=DictCursor,
        autocommit=False,
        connect_timeout=10,
    )


def get_conn():
    conn = _connect()
    return conn


def _ensure_database():
    """数据库不存在时自动创建（需要无 database 的连接）"""
    try:
        conn = _connect()
        conn.close()
    except OperationalError as e:
        if e.args and e.args[0] == 1049:  # Unknown database
            conn = _connect(db=None)
            with conn.cursor() as c:
                c.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}` "
                    f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            conn.commit()
            conn.close()
        else:
            raise


def init_db():
    """初始化数据库表"""
    _ensure_database()
    conn = get_conn()
    c = conn.cursor()

    # 用户表
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) UNIQUE NOT NULL,
            password VARCHAR(64) NOT NULL,
            role VARCHAR(20) DEFAULT 'user',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 健康档案表
    c.execute('''
        CREATE TABLE IF NOT EXISTS health_profiles (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL,
            age INT,
            gender VARCHAR(20),
            height DOUBLE,
            weight DOUBLE,
            waistline DOUBLE,
            systolic_pressure DOUBLE,
            family_history VARCHAR(20),
            has_diabetes VARCHAR(20) DEFAULT 'no',
            diabetes_type VARCHAR(50),
            assessment_score INT,
            risk_level VARCHAR(20),
            risk_desc TEXT,
            advice TEXT,
            bmi DOUBLE,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(username)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 打卡记录表
    c.execute('''
        CREATE TABLE IF NOT EXISTS checkins (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL,
            date VARCHAR(20) NOT NULL,
            type VARCHAR(20) NOT NULL,
            status INT DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(username, date, type)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 对话记录表
    c.execute('''
        CREATE TABLE IF NOT EXISTS chat_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL,
            role VARCHAR(20) NOT NULL,
            content TEXT NOT NULL,
            chat_type VARCHAR(20) DEFAULT 'ai',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    # 方案表
    c.execute('''
        CREATE TABLE IF NOT EXISTS plans (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL,
            plan_type VARCHAR(20) DEFAULT 'daily',
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')

    conn.commit()

    # 初始化演示账号（密码加密存储）
    c.execute("SELECT COUNT(*) AS cnt FROM users WHERE username='user'")
    if c.fetchone()['cnt'] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                  ('user', hash_password('user123'), 'user'))
        c.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                  ('admin', hash_password('admin123'), 'admin'))
        conn.commit()

    conn.close()


# ========== 用户相关 ==========
def register_user(username, password):
    try:
        conn = get_conn()
        c = conn.cursor()
        hashed_pwd = hash_password(password)
        c.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_pwd))
        conn.commit()
        conn.close()
        return True
    except IntegrityError:
        return False


def login_user(username, password):
    conn = get_conn()
    c = conn.cursor()
    hashed_pwd = hash_password(password)
    c.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, hashed_pwd))
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None


def get_user(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=%s", (username,))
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
         risk_level, risk_desc, advice, bmi,
         fasting_blood_glucose, exercise_frequency, smoking,
         cdsr_score, glucose_level, lifestyle_adj, total_score, need_doctor)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s) AS new
        ON DUPLICATE KEY UPDATE
            age=new.age, gender=new.gender, height=new.height,
            weight=new.weight, waistline=new.waistline,
            systolic_pressure=new.systolic_pressure,
            family_history=new.family_history,
            has_diabetes=new.has_diabetes,
            diabetes_type=new.diabetes_type,
            assessment_score=new.assessment_score,
            risk_level=new.risk_level,
            risk_desc=new.risk_desc,
            advice=new.advice,
            bmi=new.bmi,
            fasting_blood_glucose=new.fasting_blood_glucose,
            exercise_frequency=new.exercise_frequency,
            smoking=new.smoking,
            cdsr_score=new.cdsr_score,
            glucose_level=new.glucose_level,
            lifestyle_adj=new.lifestyle_adj,
            total_score=new.total_score,
            need_doctor=new.need_doctor,
            updated_at=CURRENT_TIMESTAMP
    ''', (
        username, profile.get('age'), profile.get('gender'),
        profile.get('height'), profile.get('weight'),
        profile.get('waistline'), profile.get('systolicPressure'),
        profile.get('familyHistory'), profile.get('hasDiabetes', 'no'),
        profile.get('diabetesType'), profile.get('score'),
        profile.get('riskLevel'), profile.get('riskDesc'),
        profile.get('advice'), profile.get('bmi'),
        profile.get('fastingBloodGlucose'), profile.get('exerciseFrequency'),
        profile.get('smoking'), profile.get('cdsrScore'),
        profile.get('glucoseLevel'), profile.get('lifestyleAdj'),
        profile.get('totalScore'), profile.get('needDoctor')
    ))
    conn.commit()
    conn.close()
    return True


def get_health_profile(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM health_profiles WHERE username=%s", (username,))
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
        c.execute("INSERT INTO checkins (username, date, type) VALUES (%s, %s, %s)",
                  (username, date, checkin_type))
        conn.commit()
        conn.close()
        return True
    except IntegrityError:
        return False


def cancel_checkin(username, date, checkin_type):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM checkins WHERE username=%s AND date=%s AND type=%s",
              (username, date, checkin_type))
    conn.commit()
    affected = c.rowcount
    conn.close()
    return affected > 0


def get_checkins_by_date(username, date):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT type FROM checkins WHERE username=%s AND date=%s", (username, date))
    rows = c.fetchall()
    conn.close()
    return [r['type'] for r in rows]


def get_checkin_stats(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(DISTINCT date) AS days, COUNT(*) AS total FROM checkins WHERE username=%s",
              (username,))
    row = c.fetchone()
    conn.close()
    return {'totalDays': row['days'] or 0, 'totalCheckins': row['total'] or 0}


def get_checkin_history(username, days=7):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT date, type FROM checkins 
        WHERE username=%s AND date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        ORDER BY date DESC
    ''', (username, days))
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
    c.execute("INSERT INTO chat_records (username, role, content, chat_type) VALUES (%s, %s, %s, %s)",
              (username, role, content, chat_type))
    conn.commit()
    conn.close()


def get_chat_history(username, chat_type='ai', limit=50):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT role, content, created_at FROM chat_records 
        WHERE username=%s AND chat_type=%s 
        ORDER BY id DESC LIMIT %s
    ''', (username, chat_type, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


def clear_chat_history(username, chat_type='ai'):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM chat_records WHERE username=%s AND chat_type=%s", (username, chat_type))
    conn.commit()
    conn.close()


# ========== 方案 ==========
def save_plan(username, content, plan_type='daily'):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO plans (username, plan_type, content) VALUES (%s, %s, %s)",
              (username, plan_type, json.dumps(content, ensure_ascii=False)))
    conn.commit()
    conn.close()


def get_latest_plan(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT content, created_at FROM plans 
        WHERE username=%s ORDER BY id DESC LIMIT 1
    ''', (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return {'content': json.loads(row['content']), 'createdAt': str(row['created_at'])}
    return None


# ========== 数据统计（可视化看板） ==========
CHECKIN_TYPE_NAMES = {
    'diet': '饮食控制',
    'exercise': '运动锻炼',
    'medicine': '按时服药',
    'monitor': '血糖监测',
    'sleep': '规律作息',
    'water': '足量饮水',
}
RISK_LEVEL_ORDER = ['高风险', '中风险', '低风险']
SCORE_BUCKETS = ['0-14', '15-24', '25-34', '35-51']
BMI_BUCKETS = ['偏瘦(<18.5)', '正常(18.5-24)', '超重(24-28)', '肥胖(≥28)']
AGE_BUCKETS = ['<20', '20-29', '30-39', '40-49', '50-59', '≥60']


def get_stats_overview():
    """核心指标：用户总数、累计打卡、评估人数、方案数、今日打卡"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) AS n FROM users")
    total_users = c.fetchone()['n']
    c.execute("SELECT COUNT(*) AS n FROM checkins")
    total_checkins = c.fetchone()['n']
    c.execute("SELECT COUNT(*) AS n FROM health_profiles WHERE assessment_score IS NOT NULL")
    total_assessments = c.fetchone()['n']
    c.execute("SELECT COUNT(*) AS n FROM plans")
    total_plans = c.fetchone()['n']
    c.execute("SELECT COUNT(DISTINCT username) AS n FROM checkins")
    active_users = c.fetchone()['n']
    c.execute("SELECT COUNT(*) AS n FROM checkins WHERE date=%s", (date.today().isoformat(),))
    today_checkins = c.fetchone()['n']
    conn.close()
    return {
        'totalUsers': total_users,
        'activeUsers': active_users,
        'totalCheckins': total_checkins,
        'todayCheckins': today_checkins,
        'totalAssessments': total_assessments,
        'totalPlans': total_plans,
    }


def get_checkin_trend(days=7):
    """近 N 天每日打卡次数（含当日，缺失日期补 0）"""
    start = (date.today() - timedelta(days=days - 1)).isoformat()
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT date, COUNT(*) AS cnt FROM checkins
        WHERE date >= %s
        GROUP BY date ORDER BY date
    ''', (start,))
    rows = c.fetchall()
    conn.close()
    counts = {r['date']: r['cnt'] for r in rows}
    dates, values = [], []
    for i in range(days - 1, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        dates.append(d)
        values.append(counts.get(d, 0))
    return {'dates': dates, 'counts': values}


def get_checkin_type_dist():
    """打卡类型分布（按次数降序）"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT type, COUNT(*) AS cnt FROM checkins GROUP BY type ORDER BY cnt DESC")
    rows = c.fetchall()
    conn.close()
    return [
        {'type': r['type'], 'name': CHECKIN_TYPE_NAMES.get(r['type'], r['type']), 'count': r['cnt']}
        for r in rows
    ]


def get_risk_dist():
    """风险评估等级分布（低/中/高 人数与占比）"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT risk_level, COUNT(*) AS cnt FROM health_profiles
        WHERE assessment_score IS NOT NULL AND risk_level IS NOT NULL
        GROUP BY risk_level
    ''')
    rows = c.fetchall()
    conn.close()
    counts = {r['risk_level']: r['cnt'] for r in rows}
    total = sum(counts.values()) or 1
    return {
        'total': sum(counts.values()),
        'items': [
            {'level': level, 'count': counts.get(level, 0), 'percent': round(counts.get(level, 0) * 100.0 / total, 1)}
            for level in RISK_LEVEL_ORDER
        ],
    }


def get_risk_score_dist():
    """风险评估评分分布（分桶）"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT
            CASE
                WHEN assessment_score < 15 THEN '0-14'
                WHEN assessment_score < 25 THEN '15-24'
                WHEN assessment_score < 35 THEN '25-34'
                ELSE '35-51'
            END AS bucket,
            COUNT(*) AS cnt
        FROM health_profiles
        WHERE assessment_score IS NOT NULL
        GROUP BY bucket
    ''')
    rows = c.fetchall()
    conn.close()
    counts = {r['bucket']: r['cnt'] for r in rows}
    return [
        {'bucket': b, 'count': counts.get(b, 0)}
        for b in SCORE_BUCKETS
    ]


def get_users_trend(days=30):
    """近 N 天每日新增用户（缺失日期补 0）"""
    start = (date.today() - timedelta(days=days - 1)).isoformat()
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT DATE(created_at) AS d, COUNT(*) AS cnt FROM users
        WHERE DATE(created_at) >= %s
        GROUP BY DATE(created_at) ORDER BY d
    ''', (start,))
    rows = c.fetchall()
    conn.close()
    counts = {r['d'].isoformat() if hasattr(r['d'], 'isoformat') else str(r['d']): r['cnt'] for r in rows}
    dates, values = [], []
    for i in range(days - 1, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        dates.append(d)
        values.append(counts.get(d, 0))
    return {'dates': dates, 'counts': values}


def get_profile_dist():
    """健康档案画像：BMI 分布、年龄分布、性别比例"""
    conn = get_conn()
    c = conn.cursor()

    # BMI 分布
    c.execute('''
        SELECT
            CASE
                WHEN bmi < 18.5 THEN '偏瘦(<18.5)'
                WHEN bmi < 24 THEN '正常(18.5-24)'
                WHEN bmi < 28 THEN '超重(24-28)'
                ELSE '肥胖(≥28)'
            END AS bucket,
            COUNT(*) AS cnt
        FROM health_profiles
        WHERE bmi IS NOT NULL
        GROUP BY bucket
    ''')
    bmi_rows = c.fetchall()
    bmi_counts = {r['bucket']: r['cnt'] for r in bmi_rows}

    # 年龄分布
    c.execute('''
        SELECT
            CASE
                WHEN age < 20 THEN '<20'
                WHEN age < 30 THEN '20-29'
                WHEN age < 40 THEN '30-39'
                WHEN age < 50 THEN '40-49'
                WHEN age < 60 THEN '50-59'
                ELSE '≥60'
            END AS bucket,
            COUNT(*) AS cnt
        FROM health_profiles
        WHERE age IS NOT NULL
        GROUP BY bucket
    ''')
    age_rows = c.fetchall()
    age_counts = {r['bucket']: r['cnt'] for r in age_rows}

    # 性别比例
    c.execute("SELECT gender, COUNT(*) AS cnt FROM health_profiles GROUP BY gender")
    gender_rows = c.fetchall()
    conn.close()

    gender_names = {'male': '男', 'female': '女'}
    gender_items = []
    for r in gender_rows:
        g = r['gender']
        gender_items.append({'gender': gender_names.get(g, '未知'), 'count': r['cnt']})

    return {
        'bmi': [{'bucket': b, 'count': bmi_counts.get(b, 0)} for b in BMI_BUCKETS],
        'age': [{'bucket': b, 'count': age_counts.get(b, 0)} for b in AGE_BUCKETS],
        'gender': gender_items,
    }


# ========== 管理端（AI 智能管理平台） ==========
def get_all_users():
    """返回全部用户（用户名/角色/注册时间）"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT username, role, created_at FROM users ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_chat_records(username=None, limit=200):
    """返回全部 AI 咨询记录（可按用户名筛选），按时间倒序"""
    conn = get_conn()
    c = conn.cursor()
    if username:
        c.execute('''
            SELECT username, role, content, created_at FROM chat_records
            WHERE username=%s ORDER BY id DESC LIMIT %s
        ''', (username, limit))
    else:
        c.execute('''
            SELECT username, role, content, created_at FROM chat_records
            ORDER BY id DESC LIMIT %s
        ''', (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]
