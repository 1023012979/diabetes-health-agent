"""
LLM 客户端 - 支持本地 Ollama / DeepSeek API / 本地模拟 三种模式
通过环境变量 LLM_PROVIDER 切换，默认用本地 Ollama（免费，不需要API Key）

Ollama API 和 OpenAI 完全兼容，地址：http://localhost:11434/v1
"""
import requests
import json
import os
import random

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

# Dify 配置（需要Dify实例）
DIFY_API_KEY = os.environ.get('DIFY_API_KEY', '')
DIFY_API_BASE = os.environ.get('DIFY_API_BASE', 'http://localhost/v1')
DIFY_USER_ID = os.environ.get('DIFY_USER_ID', 'diabetes-assistant-user')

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


def _call_llm(messages, temperature=0.7, max_tokens=2000):
    """统一调用LLM，根据配置选择提供商"""
    if LLM_PROVIDER == 'ollama':
        return _call_ollama(messages, temperature, max_tokens)
    elif LLM_PROVIDER == 'deepseek':
        return _call_deepseek(messages, temperature, max_tokens)
    elif LLM_PROVIDER == 'dify':
        return _call_dify(messages, temperature, max_tokens)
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


def _call_dify(messages, temperature=0.7, max_tokens=2000):
    """调用 Dify 平台 API"""
    if not DIFY_API_KEY:
        print('Dify API Key 未配置，请设置环境变量 DIFY_API_KEY')
        return None
    try:
        # 提取最后一条用户消息
        user_query = ''
        for msg in reversed(messages):
            if msg['role'] == 'user':
                user_query = msg['content']
                break

        response = requests.post(
            f'{DIFY_API_BASE}/chat-messages',
            headers={
                'Authorization': f'Bearer {DIFY_API_KEY}',
                'Content-Type': 'application/json'
            },
            json={
                'inputs': {},
                'query': user_query,
                'response_mode': 'blocking',
                'conversation_id': '',
                'user': DIFY_USER_ID
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data.get('answer', '')
    except Exception as e:
        print(f'Dify API 调用失败: {e}')
        return None


def chat_with_ai(message, history=None):
    """AI健康助手对话"""
    if LLM_PROVIDER != 'mock':
        messages = [{'role': 'system', 'content': SYSTEM_PROMPTS['ai_assistant']}]
        if history:
            for msg in history[-10:]:
                messages.append({'role': msg['role'], 'content': msg['content']})
        messages.append({'role': 'user', 'content': message})
        result = _call_llm(messages, temperature=0.7)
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


def chat_with_doctor(message, doctor_name='张医生'):
    """医师咨询"""
    if LLM_PROVIDER != 'mock':
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPTS['doctor'].replace('张医生', doctor_name)},
            {'role': 'user', 'content': message}
        ]
        result = _call_llm(messages, temperature=0.6)
        if result:
            return result

    return f'您好，我是{doctor_name}。关于您提到的问题，建议您注意生活方式的调整，定期复查。如果症状加重或有其他不适，请及时预约线下就诊。'


def assess_risk(info):
    """糖尿病风险评估"""
    # 优先用本地算法（准确、快速、不依赖大模型）
    score_result = _calc_risk_score(info)

    # 如果配置了LLM，可以用LLM生成更详细的建议
    if LLM_PROVIDER != 'mock':
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPTS['risk_assessment']},
            {'role': 'user', 'content': json.dumps(info, ensure_ascii=False)}
        ]
        result = _call_llm(messages, temperature=0.3)
        if result:
            try:
                start = result.find('{')
                end = result.rfind('}') + 1
                if start >= 0 and end > start:
                    llm_result = json.loads(result[start:end])
                    # 用LLM的建议，但分数用本地算法的（更准确）
                    score_result['riskDesc'] = llm_result.get('riskDesc', score_result['riskDesc'])
                    score_result['advice'] = llm_result.get('advice', score_result['advice'])
            except:
                pass

    return score_result


def _calc_risk_score(info):
    """本地风险评估算法（中国糖尿病风险评分表）"""
    score = 0
    age = int(info.get('age', 0))
    gender = info.get('gender', 'male')
    height = float(info.get('height', 170))
    weight = float(info.get('weight', 65))
    waistline = info.get('waistline')
    systolic_pressure = info.get('systolicPressure')
    family_history = info.get('familyHistory', 'no')

    # 年龄
    if 20 <= age <= 24: score += 0
    elif 25 <= age <= 34: score += 4
    elif 35 <= age <= 39: score += 8
    elif 40 <= age <= 44: score += 11
    elif 45 <= age <= 49: score += 12
    elif 50 <= age <= 54: score += 13
    elif 55 <= age <= 59: score += 15
    elif 60 <= age <= 64: score += 16
    elif 65 <= age <= 74: score += 18

    # BMI
    bmi = weight / ((height / 100) ** 2)
    if bmi < 22.0: score += 0
    elif bmi < 24.0: score += 1
    elif bmi < 30.0: score += 3
    else: score += 5

    # 腰围
    if waistline:
        w = float(waistline)
        if gender == 'male':
            if w < 75: score += 0
            elif w < 80: score += 3
            elif w < 85: score += 5
            elif w < 90: score += 7
            elif w < 95: score += 8
            else: score += 10
        else:
            if w < 70: score += 0
            elif w < 75: score += 3
            elif w < 80: score += 5
            elif w < 85: score += 7
            elif w < 90: score += 8
            else: score += 10

    # 收缩压
    if systolic_pressure:
        p = float(systolic_pressure)
        if p < 110: score += 0
        elif p < 120: score += 1
        elif p < 130: score += 3
        elif p < 140: score += 6
        elif p < 150: score += 7
        elif p < 160: score += 8
        else: score += 10

    # 家族史
    if family_history == 'yes':
        score += 6

    # 性别
    if gender == 'male':
        score += 2

    # 风险判断
    if score >= 25:
        risk_level = '高风险'
        risk_desc = '您的糖尿病风险评分较高，建议尽快到医院进行进一步检查。'
        advice = '1. 立即就医，进行口服葡萄糖耐量试验（OGTT）\n2. 严格控制饮食，减少高糖高脂食物摄入\n3. 增加运动量，每周至少150分钟中等强度运动\n4. 控制体重，如超重建议减重5-10%\n5. 定期监测血糖，密切关注血糖变化'
    elif score >= 15:
        risk_level = '中风险'
        risk_desc = '您的糖尿病风险评分中等，需要注意生活方式的调整。'
        advice = '1. 改善饮食习惯，控制总热量摄入\n2. 增加日常活动量，避免久坐\n3. 保持健康体重，避免腹型肥胖\n4. 每半年检查一次空腹血糖和糖化血红蛋白\n5. 学习糖尿病相关知识，提高健康意识'
    else:
        risk_level = '低风险'
        risk_desc = '您的糖尿病风险评分较低，继续保持健康的生活方式。'
        advice = '1. 保持均衡饮食，多吃蔬菜水果\n2. 坚持规律运动，每周至少150分钟\n3. 保持良好作息，避免熬夜\n4. 每年进行一次健康体检\n5. 保持积极乐观的心态'

    return {
        'score': score,
        'riskLevel': risk_level,
        'riskDesc': risk_desc,
        'advice': advice,
        'bmi': round(bmi, 1)
    }


def generate_plan(user_info):
    """生成个性化方案"""
    if LLM_PROVIDER != 'mock':
        messages = [
            {'role': 'system', 'content': SYSTEM_PROMPTS['plan_generator']},
            {'role': 'user', 'content': json.dumps(user_info, ensure_ascii=False)}
        ]
        result = _call_llm(messages, temperature=0.8)
        if result:
            try:
                start = result.find('{')
                end = result.rfind('}') + 1
                if start >= 0 and end > start:
                    plan = json.loads(result[start:end])
                    if 'diet' in plan and 'exercise' in plan:
                        return plan
            except:
                pass

    # 降级：默认方案
    return {
        'diet': [
            {'meal': '早餐', 'food': '全麦面包2片 + 煮鸡蛋1个 + 无糖豆浆250ml + 凉拌黄瓜', 'calories': '约350千卡'},
            {'meal': '上午加餐', 'food': '苹果1个（中等大小）', 'calories': '约90千卡'},
            {'meal': '午餐', 'food': '糙米饭1碗 + 清蒸鱼100g + 炒时蔬200g + 豆腐汤', 'calories': '约550千卡'},
            {'meal': '下午加餐', 'food': '无糖酸奶150g + 坚果10g', 'calories': '约150千卡'},
            {'meal': '晚餐', 'food': '杂粮粥1碗 + 鸡胸肉80g + 蒜蓉西兰花200g', 'calories': '约400千卡'}
        ],
        'exercise': [
            {'day': '周一', 'type': '快走', 'duration': '40分钟', 'intensity': '中等'},
            {'day': '周二', 'type': '游泳', 'duration': '30分钟', 'intensity': '中等'},
            {'day': '周三', 'type': '快走 + 力量训练', 'duration': '45分钟', 'intensity': '中等'},
            {'day': '周四', 'type': '骑自行车', 'duration': '40分钟', 'intensity': '中等'},
            {'day': '周五', 'type': '快走', 'duration': '40分钟', 'intensity': '中等'},
            {'day': '周六', 'type': '广场舞/羽毛球', 'duration': '60分钟', 'intensity': '中高'},
            {'day': '周日', 'type': '散步 + 拉伸', 'duration': '30分钟', 'intensity': '低'}
        ],
        'tips': [
            '控制每日总热量摄入，保持健康体重',
            '选择低升糖指数食物，少食多餐',
            '规律运动，每周至少150分钟中等强度运动',
            '定期监测血糖，做好记录',
            '保持良好心态，避免焦虑和压力'
        ]
    }
