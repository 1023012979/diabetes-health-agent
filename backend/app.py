"""
糖尿病预治智能助手 - Flask 后端
直接调用 DeepSeek API，使用 SQLite 存储数据
启动方式：python app.py
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging

# 导入本地模块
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
CORS(app)  # 允许跨域

# 初始化数据库
database.init_db()
logger.info(f'数据库初始化完成: {Config.DB_PATH}')

# ========== 真实图片加载（完全离线，本地图片转base64） ==========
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
        {'id': 1, 'name': '张明华', 'title': '主任医师', 'department': '内分泌科', 'hospital': '北京协和医院', 'avatar': img_to_base64('doctor_male1.jpg'), 'intro': '从事内分泌临床工作20余年，擅长糖尿病及并发症诊治。'},
        {'id': 2, 'name': '李雪梅', 'title': '副主任医师', 'department': '内分泌科', 'hospital': '上海瑞金医院', 'avatar': img_to_base64('doctor_female.jpg'), 'intro': '擅长妊娠糖尿病、青少年糖尿病的个体化治疗。'},
        {'id': 3, 'name': '王建国', 'title': '主治医师', 'department': '营养科', 'hospital': '广州中山医院', 'avatar': img_to_base64('doctor_male2.jpg'), 'intro': '糖尿病医学营养治疗专家，擅长饮食方案制定。'}
    ],
    'articles': [
        {'id': 1, 'title': '糖尿病患者的饮食原则', 'desc': '掌握这些饮食原则，血糖控制更轻松', 'cover': img_to_base64('article_diet.jpg'), 'views': 1280, 'author': '医学研究员', 'date': '2024-01-15', 'content': '糖尿病患者的饮食应遵循以下原则：\n\n1. 控制总热量：根据体重、年龄、活动量计算每日所需热量。\n2. 合理配餐：碳水化合物占50-60%，蛋白质15-20%，脂肪25-30%。\n3. 选择低GI食物：优先选择全谷物、蔬菜、豆类等低升糖指数食物。\n4. 少食多餐：将每日食物分成3餐+2-3次加餐，避免血糖波动。\n5. 清淡饮食：减少盐、油、糖的摄入，避免加工食品。\n6. 足量饮水：每天饮水1500-2000ml，避免含糖饮料。'},
        {'id': 2, 'title': '适合糖尿病患者的运动指南', 'desc': '科学运动，有效控糖', 'cover': img_to_base64('article_exercise.jpg'), 'views': 856, 'author': '康复治疗师', 'date': '2024-01-12', 'content': '运动是糖尿病管理的重要组成部分：\n\n1. 运动类型：以有氧运动为主，如快走、慢跑、游泳、骑自行车。\n2. 运动频率：每周至少150分钟中等强度运动，分3-5天进行。\n3. 运动时间：餐后1-2小时运动最佳，避免空腹运动。\n4. 运动强度：以微微出汗、能说话但不能唱歌为宜。\n5. 注意事项：运动前监测血糖，低于5.6mmol/L先加餐；随身携带糖果。\n6. 循序渐进：从低强度开始，逐渐增加运动量和时间。'},
        {'id': 3, 'title': '如何正确监测血糖', 'desc': '血糖监测的时间点和注意事项', 'cover': img_to_base64('article_glucose.jpg'), 'views': 1520, 'author': '糖尿病教育护士', 'date': '2024-01-10', 'content': '血糖监测是糖尿病管理的关键：\n\n1. 监测时间点：空腹、餐前、餐后2小时、睡前、夜间（必要时）。\n2. 监测频率：血糖控制差时每天4-7次；控制良好时每周2-4次。\n3. 正确操作：洗手、酒精消毒、待干、采血、吸血、记录。\n4. 目标范围：空腹4.4-7.0mmol/L，餐后2小时<10.0mmol/L。\n5. 记录分析：记录血糖值、饮食、运动、用药，定期给医生看。\n6. 定期校准：血糖仪定期与静脉血对比，确保准确性。'}
    ],
    'diabetesTypes': [
        {'id': 1, 'name': '1型糖尿病', 'desc': '胰岛β细胞破坏，胰岛素绝对缺乏', 'cover': img_to_base64('type1_insulin.jpg'),
         'mechanism': '1型糖尿病是由于胰岛β细胞被破坏，导致胰岛素绝对缺乏而引起的糖尿病。其发病与遗传因素、环境因素（如病毒感染）和自身免疫有关。',
         'clinical': '1. 起病急骤，多在20岁以前发病\n2. 典型"三多一少"症状：多饮、多食、多尿、体重减轻\n3. 易发生酮症酸中毒\n4. 空腹及餐后胰岛素水平低下',
         'treatment': '1. 胰岛素替代治疗：需终身使用胰岛素\n2. 胰岛素方案：基础+餐时胰岛素方案\n3. 血糖监测：每天至少4次\n4. 饮食控制和运动疗法'},
        {'id': 2, 'name': '2型糖尿病', 'desc': '胰岛素抵抗伴胰岛素分泌不足', 'cover': img_to_base64('type2_pills.jpg'),
         'mechanism': '2型糖尿病是由于胰岛素抵抗和胰岛β细胞功能减退导致的糖尿病。其发病与遗传因素、肥胖、久坐生活方式、高热量饮食等密切相关。',
         'clinical': '1. 起病隐匿，多在40岁以后发病\n2. 早期可无明显症状，常在体检时发现\n3. 常伴有肥胖、高血压、血脂异常\n4. 不易发生酮症酸中毒',
         'treatment': '1. 生活方式干预：饮食控制、运动、减重\n2. 口服降糖药：二甲双胍、磺脲类、DPP-4抑制剂等\n3. 胰岛素治疗：口服药控制不佳时使用\n4. 血糖监测和并发症筛查'},
        {'id': 3, 'name': '妊娠糖尿病', 'desc': '妊娠期间发生的糖代谢异常', 'cover': img_to_base64('type3_pregnant.jpg'),
         'mechanism': '妊娠糖尿病是指在妊娠期间首次发生或发现的糖代谢异常。其发病与妊娠期胎盘分泌的激素（如胎盘生乳素、雌激素、孕激素）导致胰岛素抵抗有关。',
         'clinical': '1. 多发生在妊娠中晚期\n2. 常无明显症状，通过口服葡萄糖耐量试验（OGTT）诊断\n3. 增加巨大儿、新生儿低血糖、剖宫产风险\n4. 产后多数恢复正常，但未来患2型糖尿病风险增加',
         'treatment': '1. 饮食控制：保证营养均衡，控制总热量\n2. 适当运动：散步、孕妇瑜伽\n3. 血糖监测：每天监测空腹及餐后血糖\n4. 胰岛素治疗：饮食运动控制不佳时使用'},
        {'id': 4, 'name': '其他特殊类型', 'desc': '由其他疾病或药物引起的糖尿病', 'cover': img_to_base64('type4_dna.jpg'),
         'mechanism': '其他特殊类型糖尿病包括胰岛β细胞功能基因缺陷、胰岛素作用基因缺陷、胰腺外分泌疾病、内分泌疾病、药物或化学品所致糖尿病等。',
         'clinical': '1. 有明确的病因或基础疾病\n2. 临床表现因病因不同而异\n3. 部分类型有家族遗传倾向\n4. 诊断需要特殊检查',
         'treatment': '1. 病因治疗：针对原发病进行治疗\n2. 血糖控制：根据病情选择口服药或胰岛素\n3. 遗传咨询：对遗传性糖尿病进行遗传咨询\n4. 定期随访和并发症筛查'}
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
        answer = deepseek_client.chat_with_doctor(message, doctor_name)
    else:
        answer = deepseek_client.chat_with_ai(message, history)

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


# ========== 健康检查 ==========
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
            'database': 'sqlite'
        }
    })


if __name__ == '__main__':
    print('=' * 50)
    print(f'{Config.APP_NAME} - 后端服务启动中...')
    print(f'版本: {Config.APP_VERSION}')
    print(f'数据库: SQLite ({Config.DB_PATH})')
    print(f'LLM提供商: {deepseek_client.LLM_PROVIDER}')
    if deepseek_client.LLM_PROVIDER == 'ollama':
        print(f'Ollama模型: {deepseek_client.OLLAMA_MODEL}')
        print(f'Ollama地址: {deepseek_client.OLLAMA_API_BASE}')
    elif deepseek_client.LLM_PROVIDER == 'deepseek':
        print(f'DeepSeek API: {"已启用" if deepseek_client.DEEPSEEK_API_KEY else "未配置"}')
    else:
        print('使用本地模拟数据')
    print(f'访问地址: http://{Config.HOST}:{Config.PORT}')
    print('=' * 50)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
