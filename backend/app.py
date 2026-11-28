"""
糖尿病预治智能助手 - Flask 后端
直接调用 DeepSeek API，使用 MySQL 存储数据
运行方式：python app.py
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import logging

# 导入核心模块
sys.path.insert(0, os.path.dirname(__file__))
from config import Config
import database
import deepseek_client

# ===== 日志配置 =====
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder=None)

# 托管前端静态文件（解决HTTPS混合内容问题）
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '')
print(f'前端目录: {FRONTEND_DIR}')

@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(FRONTEND_DIR, path)


@app.before_request
def _log_req():
    logger.info(f'[REQ] {request.method} {request.path} body={request.get_data(as_text=True)[:300]}')
CORS(app, resources={r"/*": {"origins": "*", "allow_headers": "*"}})

# 初始化数据库
database.init_db()
logger.info(f'数据库初始化完成: {Config.DB_PATH}')

# ========== 真实图片加载（完全本地，把图片转base64） ==========
import base64

def img_to_base64(filename):
    """读取本地图片并转成base64 data URI"""
    filepath = os.path.join(os.path.dirname(__file__), 'images', filename)
    try:
        with open(filepath, 'rb') as f:
            img_bytes = f.read()
        return 'data:image/jpeg;base64,' + base64.b64encode(img_bytes).decode('utf-8')
    except FileNotFoundError:
        logger.warning(f'图片文件不存在: {filepath}')
        return ''

# ========== 静态数据（首页展示用） ==========
STATIC_DATA = {
    'banners': [
        {'id': 1, 'title': '科学防控糖尿病', 'subtitle': '从健康生活方式开始', 'image': img_to_base64('banner_medical.jpg')},
        {'id': 2, 'title': 'AI智能健康助手', 'subtitle': '24小时在线为您解答', 'image': img_to_base64('banner_ai.jpg')},
        {'id': 3, 'title': '个性化方案定制', 'subtitle': '专属您的健康管理计划', 'image': img_to_base64('banner_plan.jpg')}
    ],
    'doctors': [
        {'id': 1, 'name': '张明远', 'title': '主任医师', 'department': '内分泌科', 'hospital': '北京协和医院', 'avatar': img_to_base64('doctor_male1.jpg'), 'intro': '从事内分泌临床工作30余年，擅长糖尿病及并发症诊治。'},
        {'id': 2, 'name': '李雪梅', 'title': '副主任医师', 'department': '内分泌科', 'hospital': '上海瑞金医院', 'avatar': img_to_base64('doctor_female.jpg'), 'intro': '擅长妊娠期糖尿病、青少年糖尿病的个性化治疗。'},
        {'id': 3, 'name': '王建明', 'title': '主治医师', 'department': '营养科', 'hospital': '广州中山医院', 'avatar': img_to_base64('doctor_male2.jpg'), 'intro': '糖尿病医学营养治疗专家，擅长膳食方案制定。'}
    ],
    'articles': [
        {'id': 1, 'title': '糖尿病饮食指南', 'summary': '如何科学选择主食、控制总热量', 'cover': img_to_base64('article_diet.jpg'), 'category': '饮食营养',
         'author': '王建明医生', 'date': '2026-09-01', 'views': 1286,
         'content': '''一、控制总热量
根据身高、体重、活动量计算每日所需热量，维持合理体重。超重者应逐步减重，每月减1-2公斤为宜。

二、主食粗细搭配
主食约占每日总热量的50%-60%。推荐杂粮饭（糙米、燕麦、藜麦、杂豆混合），每顿熟重约1拳头。减少白米饭、白馒头、白面条等精制主食。

三、优质蛋白
每餐约1掌心大小，优选鱼、虾、鸡胸肉、瘦肉、鸡蛋、豆腐。每日蛋白质占总热量15%-20%。

四、多吃蔬菜
每餐约2拳头，深色叶菜占一半以上。少油烹饪，白灼、清炒、凉拌均可。

五、吃饭顺序
先吃蔬菜 → 再吃肉蛋豆 → 最后吃主食，有助于平稳餐后血糖。

六、需要避免
含糖饮料、奶茶、甜点、油炸食品、肥肉、加工肉、白粥配咸菜。

七、餐次安排
三餐定时定量，可在两餐之间加少量低糖水果或无糖酸奶，避免暴饮暴食。'''},
        {'id': 2, 'title': '运动与血糖控制', 'summary': '适合糖友的有氧运动方案', 'cover': img_to_base64('article_exercise.jpg'), 'category': '运动健身',
         'author': '王建明医生', 'date': '2026-09-05', 'views': 968,
         'content': '''一、运动的好处
规律运动可以提高胰岛素敏感性、帮助控制体重、降低心血管风险。建议每周至少150分钟中等强度有氧运动。

二、推荐运动
快走、慢跑、骑车、游泳、椭圆机、太极拳、广场舞。膝盖不好者优选游泳或骑车。

三、运动强度
微微出汗、能说话但不能唱歌。心率约为(170-年龄)次/分。

四、运动时间
餐后1小时运动最佳，有助于降低餐后血糖峰值。避免空腹高强度运动。

五、运动频率
每周5-7次，每次30-60分钟。运动前热身5-10分钟，运动后拉伸5分钟。

六、注意事项
1. 血糖>16.7mmol/L 或有酮症时不要运动
2. 随身携带糖果，防止低血糖
3. 出现头晕、胸闷、关节痛立即停止
4. 运动后不要用高热量食物奖励自己'''},
        {'id': 3, 'title': '如何正确监测血糖', 'summary': '空腹、餐后、睡前的监测要点', 'cover': img_to_base64('article_glucose.jpg'), 'category': '血糖管理',
         'author': '张明远医生', 'date': '2026-09-10', 'views': 1523,
         'content': '''一、监测频率
新诊断、血糖控制不佳、调药期：每天4-7次（空腹+三餐后2小时+睡前）。
血糖稳定者：每周测2-4天，轮换时间点。

二、空腹血糖
指禁食8-12小时后的血糖，正常目标4.4-7.0mmol/L。早上起床后立即测，不要吃早饭、不要服药后测。

三、餐后2小时血糖
从吃第一口饭开始计时，2小时后测量。目标<10.0mmol/L。用于反映饮食和用药效果。

四、睡前血糖
睡前测量，预防夜间低血糖。目标5.6-8.3mmol/L。

五、血糖日记
记录每次测量时间、数值、饮食、运动、用药情况。复诊时带给医生看，帮助调整方案。

六、糖化血红蛋白
每3个月查一次，反映近2-3个月平均血糖。目标一般<7%。

七、注意事项
1. 血糖仪定期校准，试纸在有效期内
2. 采血手洗干净，不要挤压手指
3. 血糖<3.9mmol/L 为低血糖，立即处理
4. 记录血糖时注明身体状况（感冒、熬夜等）'''}
    ],
    'diabetesTypes': [
        {'id': 1, 'name': '1型糖尿病', 'cover': img_to_base64('type1_insulin.jpg'),
         'desc': '自身免疫性疾病，多见于青少年，需要胰岛素治疗。',
         'mechanism': '1型糖尿病是由于自身免疫系统错误地攻击并破坏胰岛β细胞，导致胰岛素绝对缺乏。遗传易感性和环境因素（如病毒感染）共同作用。',
         'clinical': '1. 起病较急，多饮、多尿、多食、体重下降明显，即"三多一少"症状。\n2. 易发生酮症酸中毒，多见于儿童和青少年。\n3. 空腹血糖显著升高，C肽水平极低。',
         'treatment': '1. 必须终身依赖胰岛素治疗，模拟生理性胰岛素分泌模式。\n2. 配合血糖监测、饮食控制和运动治疗。\n3. 定期筛查并发症，如肾病、视网膜病变、神经病变等。'},
        {'id': 2, 'name': '2型糖尿病', 'cover': img_to_base64('type2_pills.jpg'),
         'desc': '最常见的糖尿病类型，与胰岛素抵抗相关。',
         'mechanism': '2型糖尿病是由于胰岛素抵抗和胰岛β细胞功能减退导致的糖尿病。与遗传因素、肥胖、久坐生活方式、高热量饮食密切相关。',
         'clinical': '1. 起病隐匿，多在40岁以后发病，早期可无明显症状。\n2. 常伴有肥胖、高血压、血脂异常。\n3. 常在体检或因并发症就诊时发现，不易发生酮症酸中毒。',
         'treatment': '1. 生活方式干预：饮食控制、运动、减重是基础。\n2. 口服降糖药：二甲双胍、磺脲类、DPP-4抑制剂等。\n3. 口服药控制不佳时使用胰岛素，并定期监测血糖和并发症。'},
        {'id': 3, 'name': '妊娠糖尿病', 'cover': img_to_base64('type3_pregnant.jpg'),
         'desc': '孕期首次发生或发现的糖代谢异常。',
         'mechanism': '妊娠期间胎盘分泌的激素（胎盘生乳素、雌激素、孕激素等）导致胰岛素抵抗，使原本糖代谢正常的孕妇出现血糖升高。',
         'clinical': '1. 多发生在妊娠中晚期，常无明显症状。\n2. 通过口服葡萄糖耐量试验（OGTT）诊断。\n3. 增加巨大儿、新生儿低血糖、剖宫产风险。\n4. 产后多数恢复正常，但未来患2型糖尿病风险增加。',
         'treatment': '1. 饮食控制：保证营养均衡，控制总热量。\n2. 适当运动：散步、孕妇瑜伽。\n3. 血糖监测：每天监测空腹及餐后血糖。\n4. 饮食运动控制不佳时使用胰岛素。'},
        {'id': 4, 'name': '特殊类型糖尿病', 'cover': img_to_base64('type4_dna.jpg'),
         'desc': '由遗传或其他特殊病因引起的糖尿病。',
         'mechanism': '包括胰岛β细胞功能基因缺陷、胰岛素作用基因缺陷、胰腺外分泌疾病、内分泌疾病、药物或化学品所致糖尿病等。',
         'clinical': '1. 有明确的病因或基础疾病。\n2. 临床表现因病因不同而异。\n3. 部分类型有家族遗传倾向。\n4. 诊断需要特殊检查。',
         'treatment': '1. 病因治疗：针对原发病进行治疗。\n2. 血糖控制：根据病情选择口服药或胰岛素。\n3. 遗传咨询：对遗传性糖尿病进行遗传咨询。\n4. 定期随访和并发症筛查。'}
    ]
}


# ========== 错误处理 ==========
@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': '接口不存在'}), 404


@app.errorhandler(500)
def internal_error(e):
    logger.error(f'服务器内部错误: {e}')
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500


# ========== 首页数据 ==========
@app.route('/api/home', methods=['GET'])
def get_home_data():
    logger.info('获取首页数据')
    return jsonify({'success': True, 'data': STATIC_DATA})


@app.route('/api/article/<int:article_id>', methods=['GET'])
def get_article(article_id):
    article = next((a for a in STATIC_DATA['articles'] if a['id'] == article_id), None)
    if not article:
        return jsonify({'success': False, 'error': '文章不存在'}), 404
    return jsonify({'success': True, 'data': article})


@app.route('/api/diabetes-type/<int:type_id>', methods=['GET'])
def get_diabetes_type(type_id):
    dt = next((d for d in STATIC_DATA['diabetesTypes'] if d['id'] == type_id), None)
    if not dt:
        return jsonify({'success': False, 'error': '类型不存在'}), 404
    return jsonify({'success': True, 'data': dt})


# ========== 用户认证 ==========
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'error': '用户名和密码不能为空'}), 400
    if len(username) < 2 or len(password) < 6:
        return jsonify({'success': False, 'error': '用户名至少2位，密码至少6位'}), 400

    if database.register_user(username, password):
        logger.info(f'用户注册成功: {username}')
        return jsonify({'success': True, 'message': '注册成功'})
    return jsonify({'success': False, 'error': '用户名已存在'}), 409


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'error': '用户名和密码不能为空'}), 400

    user = database.login_user(username, password)
    if user:
        logger.info(f'用户登录成功: {username}')
        return jsonify({
            'success': True,
            'data': {'username': user['username'], 'role': user['role']}
        })
    logger.warning(f'用户登录失败: {username}')
    return jsonify({'success': False, 'error': '用户名或密码错误'}), 401


# ========== 健康档案 ==========
@app.route('/api/profile/<username>', methods=['GET'])
def get_profile(username):
    profile = database.get_health_profile(username)
    return jsonify({'success': True, 'data': profile})


@app.route('/api/profile/<username>', methods=['POST'])
def save_profile(username):
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    database.save_health_profile(username, data)
    logger.info(f'健康档案保存成功: {username}')
    return jsonify({'success': True, 'message': '保存成功'})


# ========== 风险评估结果落库（供 Dify 工作流调用） ==========
@app.route('/api/assessment/save', methods=['POST'])
def save_assessment():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 200
    username = data.get('username', '')
    if not username:
        return jsonify({'success': False, 'error': '缺少用户名'}), 200
    try:
        database.save_health_profile(username, data)
        return jsonify({'success': True, 'message': '保存成功'})
    except Exception as e:
        logger.error(f'评估落库失败: {e}')
        return jsonify({'success': False, 'error': str(e)}), 200


# ========== Dify 代理（解决前端跨域/混合内容问题） ==========
import requests as req_lib
DIFY_BASE = 'http://localhost/v1'

@app.route('/api/dify/<path:path>', methods=['POST', 'GET'])
def dify_proxy(path):
    api_key = request.headers.get('Authorization', '')
    url = f'{DIFY_BASE}/{path}'
    try:
        if request.method == 'POST':
            resp = req_lib.post(url, json=request.get_json(),
                                headers={'Authorization': api_key, 'Content-Type': 'application/json'},
                                timeout=120)
        else:
            resp = req_lib.get(url, headers={'Authorization': api_key}, timeout=30)
        return (resp.content, resp.status_code, resp.headers.items())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 502


# ========== 风险评估 ==========
@app.route('/api/assess', methods=['POST'])
def assess():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    result = deepseek_client.assess_risk(data)
    # 保存到档案
    profile = dict(data)
    profile.update(result)
    username = data.get('username', '')
    if username:
        database.save_health_profile(username, profile)

    logger.info(f'风险评估完成: {username}, 得分: {result.get("score")}')
    return jsonify({'success': True, 'data': result})


# ========== 方案生成 ==========
@app.route('/api/plan', methods=['POST'])
def generate_plan():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    username = data.get('username', '')
    plan = deepseek_client.generate_plan(data)
    if username:
        database.save_plan(username, plan)

    logger.info(f'方案生成完成: {username}')
    return jsonify({'success': True, 'data': plan})


@app.route('/api/plan/<username>', methods=['GET'])
def get_plan(username):
    plan = database.get_latest_plan(username)
    if plan:
        return jsonify({'success': True, 'data': plan['content']})
    return jsonify({'success': True, 'data': None})


# ========== 打卡 ==========
@app.route('/api/checkin', methods=['POST'])
def do_checkin():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    username = data.get('username', '')
    date = data.get('date', '')
    checkin_type = data.get('type', '')

    if not username or not date or not checkin_type:
        return jsonify({'success': False, 'error': '参数不完整'}), 400

    if database.add_checkin(username, date, checkin_type):
        logger.info(f'打卡成功: {username}, {date}, {checkin_type}')
        return jsonify({'success': True, 'message': '打卡成功'})
    return jsonify({'success': False, 'error': '今日已打卡'}), 409


@app.route('/api/checkin/cancel', methods=['POST'])
def cancel_checkin():
    data = request.get_json()
    username = data.get('username', '')
    date = data.get('date', '')
    checkin_type = data.get('type', '')

    if database.cancel_checkin(username, date, checkin_type):
        return jsonify({'success': True, 'message': '已取消打卡'})
    return jsonify({'success': False, 'error': '未找到打卡记录'}), 404


@app.route('/api/checkin/<username>/<date>', methods=['GET'])
def get_checkins(username, date):
    types = database.get_checkins_by_date(username, date)
    return jsonify({'success': True, 'data': types})


@app.route('/api/checkin/stats/<username>', methods=['GET'])
def get_stats(username):
    stats = database.get_checkin_stats(username)
    return jsonify({'success': True, 'data': stats})


@app.route('/api/checkin/history/<username>', methods=['GET'])
def get_history(username):
    days = request.args.get('days', 7, type=int)
    if days < 1 or days > 365:
        days = 7
    history = database.get_checkin_history(username, days)
    return jsonify({'success': True, 'data': history})


# ========== AI对话 ==========
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': '请求数据不能为空'}), 400

    username = data.get('username', '')
    message = data.get('message', '')
    chat_type = data.get('chatType', 'ai')

    if not message:
        return jsonify({'success': False, 'error': '消息不能为空'}), 400

    # 保存用户消息
    database.save_chat(username, 'user', message, chat_type)

    # 获取历史记录
    history = database.get_chat_history(username, chat_type)

    # 调用AI
    if chat_type == 'doctor':
        doctor_name = data.get('doctorName', '张医生')
        answer = deepseek_client.chat_with_doctor(message, doctor_name, username)
    else:
        answer = deepseek_client.chat_with_ai(message, history, username)

    # 保存AI回复
    database.save_chat(username, 'assistant', answer, chat_type)

    logger.info(f'AI对话: {username}, type={chat_type}')
    return jsonify({
        'success': True,
        'data': {'answer': answer, 'conversationId': f'conv_{username}'}
    })


@app.route('/api/chat/history/<username>', methods=['GET'])
def chat_history(username):
    chat_type = request.args.get('type', 'ai')
    history = database.get_chat_history(username, chat_type)
    return jsonify({'success': True, 'data': history})


@app.route('/api/chat/clear', methods=['POST'])
def clear_chat():
    data = request.get_json()
    username = data.get('username', '')
    chat_type = data.get('chatType', 'ai')
    database.clear_chat_history(username, chat_type)
    logger.info(f'清空对话: {username}, type={chat_type}')
    return jsonify({'success': True, 'message': '已清空对话记录'})


# ========== 数据统计（可视化看板） ==========
@app.route('/api/stats/overview', methods=['GET'])
def stats_overview():
    return jsonify({'success': True, 'data': database.get_stats_overview()})


@app.route('/api/stats/checkins', methods=['GET'])
def stats_checkins():
    days = request.args.get('days', 7, type=int)
    if days not in (7, 30):
        days = 7
    data = {
        'trend': database.get_checkin_trend(days),
        'typeDist': database.get_checkin_type_dist(),
    }
    return jsonify({'success': True, 'data': data})


@app.route('/api/stats/risk', methods=['GET'])
def stats_risk():
    data = {
        'levelDist': database.get_risk_dist(),
        'scoreDist': database.get_risk_score_dist(),
    }
    return jsonify({'success': True, 'data': data})


@app.route('/api/stats/users', methods=['GET'])
def stats_users():
    days = request.args.get('days', 30, type=int)
    if days <= 0 or days > 90:
        days = 30
    return jsonify({'success': True, 'data': database.get_users_trend(days)})


@app.route('/api/stats/profiles', methods=['GET'])
def stats_profiles():
    return jsonify({'success': True, 'data': database.get_profile_dist()})


# ========== 管理端（AI 智能管理平台） ==========
@app.route('/api/admin/users', methods=['GET'])
def admin_users():
    return jsonify({'success': True, 'data': database.get_all_users()})


@app.route('/api/admin/chat-records', methods=['GET'])
def admin_chat_records():
    user = request.args.get('user', '').strip()
    limit = request.args.get('limit', 200, type=int)
    if limit <= 0 or limit > 500:
        limit = 200
    return jsonify({'success': True, 'data': database.get_all_chat_records(user or None, limit)})




# ========== 打卡分析（Dify 智能打卡分析工作流） ==========
@app.route('/api/checkin/analyze', methods=['POST'])
def checkin_analyze():
    body = request.get_json(silent=True) or {}
    username = (body.get('username') or '').strip()
    if not username:
        return jsonify({'success': False, 'error': 'username 不能为空'}), 400
    report = deepseek_client.analyze_checkin(username)
    if report is None:
        return jsonify({'success': False, 'error': '打卡分析服务未配置或调用失败'}), 500
    return jsonify({'success': True, 'data': {'report': report}})


# ========== 健康资讯生成（Dify 工作流） ==========
@app.route('/api/article/generate', methods=['POST'])
def article_generate():
    body = request.get_json(silent=True) or {}
    topic = (body.get('topic') or '').strip()
    audience = (body.get('targetAudience') or '糖尿病高风险人群').strip()
    length = (body.get('articleLength') or '800字').strip()
    if not topic:
        return jsonify({'success': False, 'error': 'topic 不能为空'}), 400
    article = deepseek_client.generate_article(topic, audience, length)
    if article is None:
        return jsonify({'success': False, 'error': '文章生成服务未配置或调用失败'}), 500
    return jsonify({'success': True, 'data': {'article': article, 'topic': topic}})


# ========== 自然语言查数据库（Dify 数据管理工作流 + 只读 SQL 执行） ==========
@app.route('/api/text2sql/nl-query', methods=['POST'])
def text2sql_nl_query():
    body = request.get_json(silent=True) or {}
    intention = (body.get('intention') or '').strip()
    if not intention:
        return jsonify({'success': False, 'error': 'intention 不能为空'}), 400

    result = deepseek_client.nl2sql(intention)
    if not result:
        return jsonify({'success': False, 'error': '未能查询，请换个问法'}), 400

    # Dify 工作流已经直接执行了查询，返回 (columns, rows) 结构
    if isinstance(result, dict) and 'rows' in result:
        return jsonify({'success': True, 'data': {'columns': result['columns'], 'rows': result['rows'], 'count': result['count'], 'source': 'dify'}})

    # 否则 result 是 SQL 字符串，后端自己执行
    sql = result
    cleaned = _strip_sql_leading_comments(sql)
    first_word = cleaned.split()[0].lower() if cleaned.split() else ''
    if first_word not in _READONLY_KEYWORDS:
        return jsonify({'success': False, 'message': f'生成的 SQL 不是只读: {first_word}'}), 400

    try:
        conn = database.get_conn()
        cursor = conn.cursor()
        cursor.execute(cleaned)
        rows = cursor.fetchmany(200)
        columns = [desc[0] for desc in (cursor.description or [])]
        def _ser(v):
            return v.isoformat() if hasattr(v, 'isoformat') else v
        rows = [[_ser(row[col]) for col in columns] for row in rows]
        cursor.close(); conn.close()
        return jsonify({'success': True, 'data': {'sql': cleaned, 'columns': columns, 'rows': rows, 'count': len(rows)}})
    except Exception as e:
        logger.error(f'nl2sql 执行失败: {e}')
        return jsonify({'success': False, 'message': f'SQL 执行失败: {e}', 'sql': sql}), 400


# ========== AI 管理助手对话 ==========
@app.route('/api/admin/chat', methods=['POST'])
def admin_chat():
    body = request.get_json(silent=True) or {}
    message = (body.get('message') or '').strip()
    if not message:
        return jsonify({'success': False, 'error': 'message 不能为空'}), 400
    answer = deepseek_client.chat_with_admin(message, 'admin')
    if answer is None:
        return jsonify({'success': False, 'error': '管理助手未配置或调用失败'}), 500
    return jsonify({'success': True, 'data': {'answer': answer}})


# ========== 文章详情 ==========
@app.route('/api/article/<int:aid>', methods=['GET'])
def article_detail(aid):
    arts = STATIC_DATA.get('articles', [])
    art = next((a for a in arts if a['id'] == aid), None)
    if not art:
        return jsonify({'success': False, 'error': '文章不存在'}), 404
    return jsonify({'success': True, 'data': art})


# ========== 健康检查 ==========
@app.route('/api/debug/keys', methods=['GET'])
def debug_keys():
    import deepseek_client
    return jsonify({
        'doctor_zhang': deepseek_client.DIFY_KEYS.get('doctor_zhang', ''),
        'doctor_li': deepseek_client.DIFY_KEYS.get('doctor_li', ''),
        'doctor_wang': deepseek_client.DIFY_KEYS.get('doctor_wang', ''),
        'doctor': deepseek_client.DIFY_KEYS.get('doctor', ''),
        'chat': deepseek_client.DIFY_KEYS.get('chat', ''),
    })


@app.route('/api/health', methods=['GET'])
def health():
    provider = deepseek_client.LLM_PROVIDER
    return jsonify({
        'success': True,
        'data': {
            'status': 'running',
            'version': Config.APP_VERSION,
            'llm_provider': provider,
            'ollama_model': deepseek_client.OLLAMA_MODEL if provider == 'ollama' else None,
            'database': 'mysql'
        }
    })


# ========== Text-to-SQL 查询接口（供 Dify DATABASE_WORKFLOW 工具调用） ==========
import re as _re

# 只允许的只读 SQL 起始关键字
_READONLY_KEYWORDS = ('select', 'show', 'describe', 'desc', 'explain', 'with')


def _strip_sql_leading_comments(sql):
    """去掉 SQL 开头的 -- 行注释和 /* */ 块注释，避免绕过关键字校验"""
    while True:
        stripped = _re.sub(r'^\s*(--[^\n]*\n|/\*.*?\*/\s*)', '', sql, flags=_re.DOTALL)
        if stripped == sql:
            return stripped
        sql = stripped


@app.route('/api/text2sql/query', methods=['POST'])
def text2sql_query():
    """执行 AI 生成的只读 SQL，返回查询结果。仅允许 SELECT/SHOW/DESCRIBE/EXPLAIN/WITH，杜绝写操作。"""
    body = request.get_json(silent=True) or {}
    sql = (body.get('sql') or '').strip()
    if not sql:
        return jsonify({'success': False, 'message': '缺少 sql 参数'}), 400

    cleaned = _strip_sql_leading_comments(sql)
    first_word = cleaned.split()[0].lower() if cleaned.split() else ''
    if first_word not in _READONLY_KEYWORDS:
        return jsonify({
            'success': False,
            'message': f'仅允许只读查询（SELECT/SHOW/DESCRIBE/EXPLAIN），收到: {first_word or "空语句"}'
        }), 400

    try:
        conn = database.get_conn()
        cursor = conn.cursor()
        cursor.execute(cleaned)
        rows = cursor.fetchmany(200)  # 最多返回200行
        columns = [desc[0] for desc in (cursor.description or [])]

        def _serialize(v):
            if hasattr(v, 'isoformat'):
                return v.isoformat()
            return v

        rows = [[_serialize(row[col]) for col in columns] for row in rows]
        cursor.close()
        conn.close()
        return jsonify({
            'success': True,
            'data': {
                'columns': columns,
                'rows': rows,
                'count': len(rows)
            }
        })
    except Exception as e:
        logger.error(f'text2sql 查询失败: {e}')
        return jsonify({'success': False, 'message': f'SQL 执行失败: {e}'}), 400


if __name__ == '__main__':
    print('=' * 50)
    print(f'{Config.APP_NAME} - 后端服务启动中...')
    print(f'版本: {Config.APP_VERSION}')
    print(f'数据库: MySQL ({Config.MYSQL_HOST}:{Config.MYSQL_PORT}/{Config.MYSQL_DB})')
    print(f'LLM提供商: {deepseek_client.LLM_PROVIDER}')
    if deepseek_client.LLM_PROVIDER == 'ollama':
        print(f'Ollama模型: {deepseek_client.OLLAMA_MODEL}')
        print(f'Ollama地址: {deepseek_client.OLLAMA_API_BASE}')
    elif deepseek_client.LLM_PROVIDER == 'deepseek':
        print(f'DeepSeek API: {"已开启" if deepseek_client.DEEPSEEK_API_KEY else "未配置"}')
    else:
        print('使用本地模拟数据')
    print(f'访问地址: http://{Config.HOST}:{Config.PORT}')
    print('=' * 50)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
