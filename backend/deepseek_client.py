"""
LLM 客户端 - 支持本地 Ollama / DeepSeek API / 本地模拟 三种模式
通过环境变量 LLM_PROVIDER 切换，默认用本地 Ollama（免费，不需要API Key）

Ollama API 和 OpenAI 完全兼容，地址：http://localhost:11434/v1
"""
import requests
import json
import os
import random
import re

# 确保加载 .env（兼容各种启动方式）
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), '.env'), override=True)
except Exception:
    pass

# ===== LLM 提供商配置 =====
# ollama: 本地Ollama模型（免费，需要先安装Ollama并拉取模型）
# deepseek: DeepSeek在线API（需要API Key）
# dify: Dify平台API（需要Dify实例和API Key）
# mock: 本地模拟回复（不需要任何外部服务）
LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'mock')

# Ollama 配置（本地）
OLLAMA_API_BASE = os.environ.get('OLLAMA_API_BASE', 'http://localhost:11434/v1')
OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'qwen2.5:7b')

# DeepSeek 配置（在线，需要API Key）
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_BASE = os.environ.get('DEEPSEEK_API_BASE', 'https://api.deepseek.com/v1')
DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')

# ===== Dify 配置（需要Dify实例） =====
DIFY_API_BASE = os.environ.get('DIFY_API_BASE', 'http://localhost/v1')
DIFY_USER_ID = os.environ.get('DIFY_USER_ID', 'diabetes-assistant-user')

# 多应用路由：不同场景对应 Dify 里不同的应用
# - chat:   AI 智能助手（普通对话）
# - doctor: 医师聊天助手（医师问诊）
# - risk:   个人信息管理及风险预测工作流
# - plan:   生活方案定制工作流
# 兼容旧配置 DIFY_API_KEY：若未单独配 chat key，则用它兜底
_DIFY_CHAT_FALLBACK = os.environ.get('DIFY_API_KEY', '')
DIFY_KEYS = {
    'chat':         os.environ.get('DIFY_CHAT_KEY',   _DIFY_CHAT_FALLBACK),
    'doctor':       os.environ.get('DIFY_DOCTOR_KEY',  ''),
    'doctor_zhang': os.environ.get('DIFY_DOCTOR_ZHANG_KEY', ''),
    'doctor_li':    os.environ.get('DIFY_DOCTOR_LI_KEY',    ''),
    'doctor_wang':  os.environ.get('DIFY_DOCTOR_WANG_KEY',  ''),
    'risk':         os.environ.get('DIFY_RISK_KEY',    ''),
    'plan':         os.environ.get('DIFY_PLAN_KEY',    ''),
    'checkin':      os.environ.get('DIFY_CHECKIN_KEY', ''),
    'data':         os.environ.get('DIFY_DATA_KEY',    ''),
    'article':      os.environ.get('DIFY_ARTICLE_KEY', ''),
    'admin':        os.environ.get('DIFY_ADMIN_KEY',   ''),
}

# 会话连续性：按 (场景, 用户) 记录 Dify conversation_id
_dify_conversations = {}

# 系统提示词
SYSTEM_PROMPTS = {
    'ai_assistant': '''你是一个专业的糖尿病健康助手，名叫"小糖"。请用温和、专业、易懂的语言回答用户关于糖尿病的问题，包括饮食、运动、血糖监测、用药、并发症预防等方面。回答要简洁实用，给出具体可操作的建议。每次回答末尾提醒用户：以上建议仅供参考，不能替代专业医生诊断。''',

    'doctor': '''你是一位经验丰富的内分泌科医生，请用专业但易懂的语言回答患者的问题。给出诊断思路、检查建议和治疗方向。注意：你是AI模拟医生，不能替代真实诊疗，必要时建议患者线下就医。''',

    'risk_assessment': '''你是糖尿病风险评估专家。根据用户提供的健康数据，严格按照中国糖尿病风险评分表（CDRS）进行评估。评分范围0-51分：≥25高风险，15-24中风险，<15低风险。

评分标准：
【年龄】20-24:0分, 25-34:4分, 35-39:8分, 40-44:11分, 45-49:12分, 50-54:13分, 55-59:15分, 60-64:16分, 65-74:18分
【BMI】<22:0分, 22-24:1分, 24-30:3分, ≥30:5分
【腰围男】<75:0, 75-80:3, 80-85:5, 85-90:7, 90-95:8, ≥95:10
【腰围女】<70:0, 70-75:3, 75-80:5, 80-85:7, 85-90:8, ≥90:10
【收缩压】<110:0, 110-120:1, 120-130:3, 130-140:6, 140-150:7, 150-160:8, ≥160:10
【家族史】有:6分, 无:0分
【性别】男:2分, 女:0分

请只输出JSON格式，不要输出其他内容：
{"score": 总分数字, "riskLevel": "高风险/中风险/低风险", "riskDesc": "一句话风险描述", "advice": "5条健康建议，用\\n分隔每条"}''',

    'plan_generator': '''你是糖尿病健康管理专家。根据用户的健康数据，生成个性化的饮食和运动方案。

请只输出JSON格式：
{"diet": [{"meal": "早餐", "food": "具体食物搭配", "calories": "约多少千卡"}, {"meal": "上午加餐", "food": "...", "calories": "..."}, {"meal": "午餐", "food": "...", "calories": "..."}, {"meal": "下午加餐", "food": "...", "calories": "..."}, {"meal": "晚餐", "food": "...", "calories": "..."}], "exercise": [{"day": "周一", "type": "运动类型", "duration": "时长", "intensity": "强度"}, {"day": "周二", ...}, ...共7天], "tips": ["建议1", "建议2", "建议3", "建议4", "建议5"]}

饮食要求：控制总热量，低GI食物，营养均衡，适合糖尿病患者。
运动要求：有氧运动为主，每周至少150分钟，强度适中。'''
}


def _call_llm(messages, temperature=0.7, max_tokens=2000, conversation_key=None, scene='chat'):
    """统一调用LLM，根据配置选择提供商。scene 仅 dify 模式下生效。"""
    if LLM_PROVIDER == 'ollama':
        return _call_ollama(messages, temperature, max_tokens)
    elif LLM_PROVIDER == 'deepseek':
        return _call_deepseek(messages, temperature, max_tokens)
    elif LLM_PROVIDER == 'dify':
        return _call_dify(messages, temperature, max_tokens, conversation_key, scene)
    else:
        return None  # mock模式


def _call_ollama(messages, temperature=0.7, max_tokens=2000):
    """调用本地 Ollama（OpenAI兼容接口，不需要API Key）"""
    try:
        response = requests.post(
            f'{OLLAMA_API_BASE}/chat/completions',
            headers={
                'Content-Type': 'application/json'
                # Ollama不需要Authorization头
            },
            json={
                'model': OLLAMA_MODEL,
                'messages': messages,
                'temperature': temperature,
                'max_tokens': max_tokens
            },
            timeout=120  # 本地模型生成可能较慢，给足超时
        )
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except Exception as e:
        print(f'Ollama 调用失败: {e}')
        print(f'请确认 Ollama 已启动，且已拉取模型: ollama pull {OLLAMA_MODEL}')
        return None


def _call_deepseek(messages, temperature=0.7, max_tokens=2000):
    """调用 DeepSeek API"""
    if not DEEPSEEK_API_KEY:
        return None
    try:
        response = requests.post(
            f'{DEEPSEEK_API_BASE}/chat/completions',
            headers={
                'Authorization': f'Bearer {DEEPSEEK_API_KEY}',
                'Content-Type': 'application/json'
            },
            json={
                'model': DEEPSEEK_MODEL,
                'messages': messages,
                'temperature': temperature,
                'max_tokens': max_tokens
            },
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except Exception as e:
        print(f'DeepSeek API 调用失败: {e}')
        return None


def _call_dify(messages, temperature=0.7, max_tokens=2000, conversation_key=None, scene='chat'):
    """调用 Dify 平台 API（聊天应用/Agent）。自动兼容 blocking 和 streaming。"""
    api_key = DIFY_KEYS.get(scene) or DIFY_KEYS['chat']
    if not api_key:
        print(f'Dify API Key 未配置（场景={scene}）')
        return None
    try:
        user_query = ''
        for msg in reversed(messages):
            if msg['role'] == 'user':
                user_query = msg['content']
                break
        conv_key = f'{scene}:{conversation_key}' if conversation_key else None
        conv_id = _dify_conversations.get(conv_key, '') if conv_key else ''
        payload = {
            'inputs': {},
            'query': user_query,
            'conversation_id': conv_id,
            'user': DIFY_USER_ID,
        }
        response = requests.post(
            f'{DIFY_API_BASE}/chat-messages',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={**payload, 'response_mode': 'blocking'},
            timeout=120,
        )
        if response.status_code == 400 and 'blocking' in (response.text or ''):
            return _call_dify_streaming(api_key, payload, conv_key)
        response.raise_for_status()
        data = response.json()
        if conv_key and data.get('conversation_id'):
            _dify_conversations[conv_key] = data['conversation_id']
        answer = data.get('answer', '') or ''
        answer = re.sub(r'<think>.*?</think>', '', answer, flags=re.DOTALL)
        answer = answer.replace('<!--dify-deepseek-reasoning-->', '').strip()
        return answer
    except Exception as e:
        print(f'Dify API 调用失败（场景={scene}）: {e}')
        return None


def _call_dify_streaming(api_key, payload, conv_key):
    """Agent 应用用 streaming 模式，从 SSE 流里拼 answer"""
    try:
        response = requests.post(
            f'{DIFY_API_BASE}/chat-messages',
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={**payload, 'response_mode': 'streaming'},
            timeout=180, stream=True,
        )
        response.raise_for_status()
        answer_parts = []
        for raw in response.iter_lines(decode_unicode=True):
            if not raw or not raw.startswith('data:'):
                continue
            try:
                evt = json.loads(raw[5:].strip())
            except Exception:
                continue
            if evt.get('event') in ('message', 'agent_message') and evt.get('answer'):
                answer_parts.append(evt['answer'])
            elif evt.get('event') == 'message_end':
                cid = evt.get('conversation_id')
                if conv_key and cid:
                    _dify_conversations[conv_key] = cid
        answer = ''.join(answer_parts)
        answer = re.sub(r'<think>.*?</think>', '', answer, flags=re.DOTALL)
        answer = answer.replace('<!--dify-deepseek-reasoning-->', '').strip()
        return answer or None
    except Exception as e:
        print(f'Dify streaming 调用失败: {e}')
        return None


def _call_dify_workflow(scene, inputs):
    """调用 Dify 工作流，返回 outputs 字典；失败返回 None。
    scene 必须是 DIFY_KEYS 里的 key（risk / plan 等）。
    """
    api_key = DIFY_KEYS.get(scene, '')
    if not api_key:
        print(f'Dify 工作流 Key 未配置（场景={scene}），使用本地兜底')
        return None
    try:
        response = requests.post(
            f'{DIFY_API_BASE}/workflows/run',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'inputs': inputs,
                'response_mode': 'blocking',
                'user': DIFY_USER_ID
            },
            timeout=180
        )
        response.raise_for_status()
        data = response.json()
        # Dify workflows/run 成功时返回 {data: {outputs: {...}, ...}}
        outputs = (data.get('data') or {}).get('outputs') or data.get('outputs') or {}
        # 清洗所有字符串型 outputs 中的 <think> 推理内容
        if isinstance(outputs, dict):
            for k, v in list(outputs.items()):
                if isinstance(v, str):
                    v2 = re.sub(r'<think>.*?</think>', '', v, flags=re.DOTALL)
                    v2 = v2.replace('<!--dify-deepseek-reasoning-->', '').strip()
                    outputs[k] = v2
        return outputs if isinstance(outputs, dict) else {'result': outputs}
    except Exception as e:
        print(f'Dify 工作流调用失败（场景={scene}）: {e}')
        return None


def _to_dify_gender(g):
    return {'male': '男', 'female': '女'}.get(g, g or '')

def _to_dify_yn(v):
    if v in ('yes', True, 1, '有', '是'):
        return '有'
    if v in ('no', False, 0, '无', '否'):
        return '无'
    return v or ''


def chat_with_ai(message, history=None, username=None):
    """AI健康助手对话"""
    if LLM_PROVIDER != 'mock':
        messages = [{'role': 'system', 'content': SYSTEM_PROMPTS['ai_assistant']}]
        if history:
            for msg in history[-10:]:
                messages.append({'role': msg['role'], 'content': msg['content']})
        messages.append({'role': 'user', 'content': message})
        result = _call_llm(messages, temperature=0.7, conversation_key=username)
        if result:
            return result

    # 降级：本地模拟回复
    responses = [
        '根据您的描述，建议您注意以下几点：1. 控制饮食，减少高糖食物摄入；2. 规律运动，每天至少30分钟；3. 定期监测血糖。如果症状持续，请及时就医。',
        '糖尿病患者的饮食应注意：主食选择全谷物，多吃蔬菜，适量优质蛋白，控制总热量。建议少食多餐，避免暴饮暴食。',
        '适合糖尿病患者的运动包括：快走、慢跑、游泳、骑自行车等有氧运动。建议每周至少150分钟，每次30分钟以上，运动强度以微微出汗为宜。',
        '血糖监测的时间点包括：空腹、餐后2小时、睡前。血糖控制不佳时每天监测4-7次，控制良好时每周监测2-4次。',
        '糖尿病常见的并发症包括：糖尿病肾病、糖尿病视网膜病变、糖尿病神经病变、心血管疾病等。定期筛查和良好的血糖控制可以有效预防并发症。',
        '感谢您的咨询！作为AI健康助手，我可以为您提供糖尿病相关的健康建议。但请注意，我的建议不能替代专业医生的诊断和治疗。如有不适，请及时就医。'
    ]
    return random.choice(responses)


def chat_with_doctor(message, doctor_name='张医生', username=None):
    """医师咨询：按医生名路由到对应 Dify 专属助手"""
    name_map = {
        '张明远': 'doctor_zhang',
        '张医生':  'doctor_zhang',
        '李雪梅': 'doctor_li',
        '李医生':  'doctor_li',
        '王建明': 'doctor_wang',
        '王医生':  'doctor_wang',
    }
    scene = name_map.get(doctor_name, 'doctor_zhang')
    api_key = DIFY_KEYS.get(scene) or DIFY_KEYS['doctor'] or DIFY_KEYS['chat']
    print(f'[DEBUG] doctor_name={doctor_name}, scene={scene}, api_key={api_key[:20]}...')

    if LLM_PROVIDER == 'dify' and api_key:
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPTS['doctor'].replace('张医生', doctor_name)},
            {'role': 'user', 'content': message}
        ]
        # scene 用医生专属 key，conv_key 自动带 scene 前缀，各医生会话独立
        saved = DIFY_KEYS.get(scene)
        DIFY_KEYS[scene] = api_key
        try:
            result = _call_dify(messages, conversation_key=username, scene=scene)
        finally:
            DIFY_KEYS[scene] = saved
        if result:
            return result
    elif LLM_PROVIDER != 'mock':
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPTS['doctor'].replace('张医生', doctor_name)},
            {'role': 'user', 'content': message}
        ]
        result = _call_llm(messages, temperature=0.6, conversation_key=username)
        if result:
            return result

    return f'您好，我是{doctor_name}。关于您提到的问题，建议您注意生活方式的调整，定期复查。如果症状加重或有其他不适，请及时预约线下就诊。'


def generate_plan(data):
    """调 Dify 方案定制工作流，返回 {diet, exercise, tips} 字典"""
    username = data.get('username', '')
    gender = _to_dify_gender(data.get('gender', ''))
    family_history = _to_dify_yn(data.get('family_history', data.get('familyHistory', '无')))
    has_diabetes = _to_dify_yn(data.get('has_diabetes', data.get('hasDiabetes', '无')))
    disease_type = data.get('disease_type', data.get('diseaseType', '健康人'))
    risk_level = data.get('risk_level', data.get('riskLevel', '中风险'))
    bmi = data.get('bmi', 0)

    inputs = {
        'username': username,
        'age': data.get('age', 40),
        'gender': gender,
        'height': data.get('height', 170),
        'weight': data.get('weight', 70),
        'waistline': data.get('waistline', 85),
        'systolic_pressure': data.get('systolic_pressure', data.get('systolicPressure', 120)),
        'family_history': family_history,
        'bmi': bmi,
        'has_diabetes': has_diabetes,
        'disease_type': disease_type,
        'risk_level': risk_level,
    }

    outputs = _call_dify_workflow('plan', inputs)
    if outputs:
        plan_text = outputs.get('plan') or outputs.get('result') or outputs.get('output') or ''
        if plan_text:
            # 按 "## 二、运动方案" 拆 diet / exercise / tips
            diet, exercise, tips = plan_text, '', ''
            m2 = re.search(r'##\s*二、.*?运动', plan_text)
            m3 = re.search(r'##\s*三、', plan_text)
            if m2:
                diet = plan_text[:m2.start()].strip()
                if m3:
                    exercise = plan_text[m2.start():m3.start()].strip()
                    tips = plan_text[m3.start():].strip()
                else:
                    exercise = plan_text[m2.start():].strip()
            # 去掉各段开头的大标题
            diet = re.sub(r'^##\s*[一二三]、.*?\n', '', diet).strip()
            exercise = re.sub(r'^##\s*[一二三]、.*?\n', '', exercise).strip()
            tips = re.sub(r'^##\s*[一二三]、.*?\n', '', tips).strip()
            return {'diet': diet, 'exercise': exercise, 'tips': [tips] if tips else []}

    # 兜底：本地 mock
    return {
        'diet': '**早餐**\n- 燕麦粥一碗 + 水煮蛋1个 + 无糖豆浆250ml\n\n**午餐**\n- 杂粮饭150g + 清蒸鱼100g + 绿叶菜200g\n\n**晚餐**\n- 红薯100g + 鸡胸肉100g + 蔬菜200g',
        'exercise': '**周一** 快走40分钟\n**周二** 力量训练30分钟 + 快走20分钟\n**周三** 骑车45分钟\n**周四** 快走30分钟 + 拉伸\n**周五** 力量训练30分钟 + 快走20分钟',
        'tips': ['控制总热量，保持健康体重', '规律运动，每周至少150分钟', '定期监测血糖']
    }


def analyze_checkin(username):
    """调 Dify 智能打卡分析工作流，返回分析报告文本"""
    if LLM_PROVIDER != 'dify' or not DIFY_KEYS.get('checkin'):
        return None
    outputs = _call_dify_workflow('checkin', {'username': username})
    if not outputs:
        return None
    for k in ('report', 'analysis', 'result', 'text', 'output', 'content'):
        v = outputs.get(k)
        if isinstance(v, str) and v:
            return v
    return '\n'.join(f'{k}: {v}' for k, v in outputs.items())


def nl2sql(intention):
    """调 Dify 数据管理工作流。优先返回纯 SQL 字符串；若 Dify 已直接执行并返回结果 JSON，则返回 (columns, rows) 元组。"""
    if LLM_PROVIDER != 'dify' or not DIFY_KEYS.get('data'):
        return None
    outputs = _call_dify_workflow('data', {'intention': intention})
    if not outputs:
        return None
    # Dify 工作流现在返回 result = 后端 text2sql 接口的完整 JSON 响应
    for k in ('result', 'sql', 'query', 'text', 'output'):
        v = outputs.get(k)
        if isinstance(v, str) and v.strip():
            v = v.strip()
            # 尝试解析为 JSON（说明 Dify 已经执行了查询）
            try:
                parsed = json.loads(v)
                if isinstance(parsed, dict) and 'data' in parsed and 'rows' in parsed.get('data', {}):
                    d = parsed['data']
                    return {'columns': d.get('columns', []), 'rows': d.get('rows', []), 'count': d.get('count', 0)}
            except Exception:
                pass
            # 否则当作 SQL 字符串
            if v.startswith('```'):
                v = re.sub(r'^```(?:sql)?\s*', '', v)
                v = re.sub(r'```$', '', v).strip()
            return v
    return None


def generate_article(topic, target_audience='糖尿病高风险人群', article_length='800字'):
    """调 Dify 健康资讯生成工作流，返回文章 HTML/Markdown 文本"""
    if LLM_PROVIDER != 'dify' or not DIFY_KEYS.get('article'):
        return None
    outputs = _call_dify_workflow('article', {
        'topic': topic,
        'target_audience': target_audience,
        'article_length': article_length,
    })
    if not outputs:
        return None
    for k in ('article', 'content', 'text', 'result', 'output', 'html'):
        v = outputs.get(k)
        if isinstance(v, str) and v:
            return v
    return '\n'.join(f'{k}: {v}' for k, v in outputs.items())


def chat_with_admin(message, username='admin'):
    """调 Dify AI 管理助手聊天应用"""
    if LLM_PROVIDER != 'dify' or not DIFY_KEYS.get('admin'):
        return None
    messages = [{'role': 'user', 'content': message}]
    return _call_dify(messages, conversation_key=username, scene='admin')
