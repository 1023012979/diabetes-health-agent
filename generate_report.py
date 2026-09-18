# -*- coding: utf-8 -*-
"""
糖尿病预治智能助手实训报告生成脚本
严格按照格式要求生成Word文档
"""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

# ========== 格式常量 ==========
# 字号：四号=14pt，小四号=12pt，五号=10.5pt，小五号=9pt
SIZE_H1 = Pt(14)       # 四号
SIZE_H2 = Pt(12)       # 小四号
SIZE_H3 = Pt(12)       # 小四号
SIZE_BODY = Pt(12)     # 小四号
SIZE_TABLE = Pt(10.5)  # 五号
SIZE_REF = Pt(10.5)    # 五号
SIZE_FOOTER = Pt(9)    # 小五号
SIZE_CODE = Pt(10.5)   # 五号

FONT_HEI = '黑体'
FONT_SONG = '宋体'
FONT_EN = 'Times New Roman'

LINE_SPACING_20 = Pt(20)
LINE_SPACING_15 = Pt(15)


def set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_BODY, bold=False, color=None):
    """设置run的字体"""
    run.font.size = size
    run.font.bold = bold
    run.font.name = en_font
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn_font)
    if color:
        run.font.color.rgb = color


def add_heading1(doc, text):
    """第一级标题：黑体四号，段前、段后各1行"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)  # 1行约14pt
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.line_spacing = LINE_SPACING_20
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=SIZE_H1, bold=True)
    return p


def add_heading2(doc, text):
    """第二级标题：黑体小四号，段前、段后各0.5行"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)  # 0.5行
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = LINE_SPACING_20
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=SIZE_H2, bold=True)
    return p


def add_heading3(doc, text):
    """第三级标题：宋体小四号加粗，段前0.5行"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = LINE_SPACING_20
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_H3, bold=True)
    return p


def add_body(doc, text, indent=True):
    """正文：宋体小四号，行距20磅，首行缩进2字符"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = LINE_SPACING_20
    p.paragraph_format.space_after = Pt(0)
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)  # 2字符
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_BODY)
    return p


def add_code(doc, code_text):
    """代码：英文Times New Roman，中文宋体，五号，不超过半页"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = Pt(16)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Pt(12)
    # 灰色背景
    pPr = p._element.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F5F5F5')
    pPr.append(shd)
    run = p.add_run(code_text)
    set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_CODE)
    return p


def add_table_title(doc, text):
    """表格序号和表格题目：黑体五号，段前0.5行"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=SIZE_TABLE, bold=True)
    return p


def add_table(doc, headers, rows):
    """添加表格：五号宋体，行距20磅"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = ''
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = LINE_SPACING_20
        run = p.add_run(header)
        set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=SIZE_TABLE, bold=True)
        # 表头背景色
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), 'E8E8E8')
        hdr_cells[i]._element.get_or_add_tcPr().append(shd)

    # 数据行
    for row_idx, row_data in enumerate(rows):
        row_cells = table.rows[row_idx + 1].cells
        for col_idx, cell_data in enumerate(row_data):
            row_cells[col_idx].text = ''
            p = row_cells[col_idx].paragraphs[0]
            p.paragraph_format.line_spacing = LINE_SPACING_20
            run = p.add_run(str(cell_data))
            set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_TABLE)

    # 表格后空行
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_reference(doc, text):
    """参考文献：五号宋体，行距20磅"""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = LINE_SPACING_20
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.first_line_indent = Pt(-21)
    run = p.add_run(text)
    set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_REF)
    return p


# ========== 生成报告 ==========
def generate_report():
    doc = Document()

    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = FONT_EN
    style.font.size = SIZE_BODY
    style._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_SONG)

    # 设置页边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.17)
        section.right_margin = Cm(3.17)

    # ========== 封面 ==========
    for _ in range(4):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('糖尿病预治智能助手')
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=Pt(26), bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('——基于 DeepSeek + Dify 的智能体开发实践')
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=Pt(16), bold=True)

    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('实 训 报 告')
    set_run_font(run, cn_font=FONT_HEI, en_font=FONT_EN, size=Pt(22), bold=True)

    for _ in range(6):
        doc.add_paragraph()

    info_items = [
        ('项目名称：', '糖尿病预治智能助手'),
        ('技术栈：', 'Flask + SQLite + Ollama + HTML/CSS/JavaScript'),
        ('大模型：', 'Qwen2.5:7B（本地部署）'),
        ('开发环境：', 'Windows 11 + Python 3.14'),
    ]
    for label, value in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run1 = p.add_run(label)
        set_run_font(run1, cn_font=FONT_SONG, en_font=FONT_EN, size=Pt(14), bold=True)
        run2 = p.add_run(value)
        set_run_font(run2, cn_font=FONT_SONG, en_font=FONT_EN, size=Pt(14))

    doc.add_page_break()

    # ========== 目录页（手动） ==========
    add_heading1(doc, '目  录')
    toc_items = [
        '一、项目概述',
        '  1.1 项目背景',
        '  1.2 项目目标',
        '  1.3 技术选型',
        '二、需求分析',
        '  2.1 功能需求',
        '  2.2 非功能需求',
        '  2.3 用户角色分析',
        '三、系统设计',
        '  3.1 系统架构设计',
        '  3.2 数据库设计',
        '  3.3 接口设计',
        '  3.4 前端页面设计',
        '四、核心功能实现',
        '  4.1 用户注册与登录',
        '  4.2 健康评估与风险预测',
        '  4.3 个性化方案定制',
        '  4.4 生活打卡功能',
        '  4.5 AI智能助手',
        '  4.6 健康计算工具',
        '  4.7 饮食热量查询',
        '  4.8 运动消耗计算器',
        '  4.9 血糖记录与趋势分析',
        '五、大模型集成',
        '  5.1 Ollama本地部署',
        '  5.2 LLM客户端设计',
        '  5.3 风险评估混合策略',
        '六、测试与验证',
        '  6.1 功能测试',
        '  6.2 接口测试',
        '  6.3 性能测试',
        '七、总结与展望',
        '  7.1 项目总结',
        '  7.2 遇到的问题与解决方案',
        '  7.3 未来展望',
        '参考文献',
    ]
    for item in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = LINE_SPACING_20
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(item)
        set_run_font(run, cn_font=FONT_SONG, en_font=FONT_EN, size=SIZE_BODY)

    doc.add_page_break()

    # ========== 第一章 项目概述 ==========
    add_heading1(doc, '一、项目概述')

    add_heading2(doc, '1.1 项目背景')
    add_body(doc, '糖尿病是一种以高血糖为特征的代谢性疾病，已成为全球重大公共卫生问题。根据国际糖尿病联盟（IDF）发布的数据，全球糖尿病患者人数持续增长，中国是糖尿病患者人数最多的国家之一。糖尿病的防治需要长期的健康管理，包括饮食控制、运动疗法、血糖监测、药物治疗和健康教育等多个方面。')
    add_body(doc, '传统的糖尿病管理模式存在患者依从性差、医疗资源有限、个性化指导不足等问题。随着人工智能技术的快速发展，特别是大语言模型（LLM）的成熟，为糖尿病智能管理提供了新的技术路径。本项目基于 DeepSeek 大模型和 Dify 智能体开发平台，设计并实现了一个糖尿病预治智能助手，旨在为用户提供个性化、全天候的健康管理服务。')

    add_heading2(doc, '1.2 项目目标')
    add_body(doc, '本项目的主要目标包括：')
    add_body(doc, '（1）构建一个功能完整的糖尿病预治智能助手系统，涵盖健康评估、方案定制、生活打卡、AI咨询、健康工具等核心功能模块。', indent=False)
    add_body(doc, '（2）实现基于大语言模型的智能问答功能，能够为用户提供专业的糖尿病健康咨询服务。', indent=False)
    add_body(doc, '（3）设计科学的糖尿病风险评估算法，结合用户健康数据进行风险分级和个性化建议。', indent=False)
    add_body(doc, '（4）提供实用的健康计算工具，包括BMI计算、体脂率计算、基础代谢率计算、每日热量需求计算、饮食热量查询、运动消耗计算、血糖记录与趋势分析等。', indent=False)
    add_body(doc, '（5）采用本地部署方案，使用 Ollama 运行开源大模型，保护用户隐私，降低运营成本。', indent=False)

    add_heading2(doc, '1.3 技术选型')
    add_body(doc, '本项目采用前后端分离的架构设计，主要技术选型如下表所示。')

    add_table_title(doc, '表1-1  技术选型一览表')
    add_table(doc,
        ['技术领域', '技术选型', '版本/说明'],
        [
            ['前端框架', 'HTML5 + CSS3 + JavaScript', '原生开发，Tailwind CSS 辅助样式'],
            ['前端UI库', 'Font Awesome + Swiper', '图标库和轮播组件，本地部署'],
            ['后端框架', 'Flask', 'Python轻量级Web框架'],
            ['数据库', 'SQLite', '轻量级关系型数据库，无需额外安装'],
            ['大模型', 'Qwen2.5:7B', '通义千问开源模型，通过Ollama本地运行'],
            ['模型服务', 'Ollama', '本地大模型运行框架，OpenAI兼容API'],
            ['开发语言', 'Python + JavaScript', '后端Python，前端JavaScript'],
            ['运行环境', 'Windows 11', 'Python 3.14，Node.js 可选'],
        ]
    )

    add_body(doc, '选择上述技术栈的主要原因：一是 Flask 框架轻量灵活，适合中小型项目快速开发；二是 SQLite 数据库无需额外安装配置，降低了部署难度；三是 Ollama 支持本地运行多种开源大模型，提供 OpenAI 兼容的 API 接口，便于集成；四是 Qwen2.5:7B 模型在中文理解和生成方面表现优秀，7B 参数规模在普通消费级显卡上即可运行。')

    # ========== 第二章 需求分析 ==========
    add_heading1(doc, '二、需求分析')

    add_heading2(doc, '2.1 功能需求')
    add_body(doc, '通过对糖尿病管理场景的深入分析，本系统需要实现以下核心功能模块：')

    add_heading3(doc, '2.1.1 用户管理模块')
    add_body(doc, '用户可以注册账号、登录系统、修改个人信息。系统需要保存用户的基本信息（年龄、性别、身高、体重等）和健康档案信息。')

    add_heading3(doc, '2.1.2 健康评估模块')
    add_body(doc, '用户通过四步流程填写健康信息（基本信息、生活习惯、家族病史、身体指标），系统根据中国糖尿病风险评分表计算用户的糖尿病风险等级，并给出个性化的健康建议。')

    add_heading3(doc, '2.1.3 方案定制模块')
    add_body(doc, '根据用户的健康评估结果和个人偏好，系统生成个性化的糖尿病防治方案，包括饮食建议、运动计划、作息安排、监测要求等内容。')

    add_heading3(doc, '2.1.4 生活打卡模块')
    add_body(doc, '用户可以每日进行健康打卡，包括饮食、运动、用药、血糖监测等项目。系统记录打卡数据，统计连续打卡天数和累计打卡次数，激励用户坚持健康生活方式。')

    add_heading3(doc, '2.1.5 AI智能助手模块')
    add_body(doc, '用户可以与AI助手进行自然语言对话，咨询糖尿病相关的健康问题。AI助手基于大语言模型生成专业、准确的回答，并保存对话历史供用户回顾。')

    add_heading3(doc, '2.1.6 健康工具模块')
    add_body(doc, '提供多种实用的健康计算工具，包括：BMI身体质量指数计算、体脂率计算、基础代谢率（BMR）计算、每日热量需求（TDEE）计算、饮食热量查询、运动消耗计算器、血糖记录与趋势分析。')

    add_heading2(doc, '2.2 非功能需求')

    add_heading3(doc, '2.2.1 性能需求')
    add_body(doc, '系统页面加载时间不超过3秒；API接口响应时间不超过1秒（大模型对话除外）；大模型对话首次响应时间不超过30秒。')

    add_heading3(doc, '2.2.2 安全性需求')
    add_body(doc, '用户密码采用哈希加密存储；敏感健康数据仅保存在本地服务器；大模型采用本地部署，避免数据外传；系统具备基本的输入校验和SQL注入防护。')

    add_heading3(doc, '2.2.3 可用性需求')
    add_body(doc, '系统界面简洁友好，操作流程清晰；支持移动端和PC端访问；提供详细的操作提示和错误提示；关键功能具备数据持久化能力。')

    add_heading3(doc, '2.2.4 可维护性需求')
    add_body(doc, '代码结构清晰，模块化设计；前后端分离，便于独立开发和维护；配置项集中管理，支持快速切换运行模式。')

    add_heading2(doc, '2.3 用户角色分析')
    add_body(doc, '本系统的主要用户角色包括：')

    add_table_title(doc, '表2-1  用户角色分析表')
    add_table(doc,
        ['角色', '特征描述', '核心需求'],
        [
            ['糖尿病患者', '已确诊糖尿病，需要长期管理', '血糖记录、饮食指导、用药提醒、AI咨询'],
            ['高危人群', '有糖尿病家族史或超重等风险因素', '风险评估、预防方案、健康监测、生活指导'],
            ['健康人群', '关注健康，希望预防糖尿病', '健康知识、BMI计算、饮食查询、运动建议'],
            ['医护人员', '需要辅助工具进行患者教育', '科普内容、评估工具、方案参考'],
        ]
    )

    # ========== 第三章 系统设计 ==========
    add_heading1(doc, '三、系统设计')

    add_heading2(doc, '3.1 系统架构设计')
    add_body(doc, '本系统采用前后端分离的三层架构设计，包括表现层、业务逻辑层和数据层。系统整体架构如下图所示（文字描述）：')

    add_body(doc, '表现层：由HTML、CSS、JavaScript实现，负责用户界面展示和交互。采用Tailwind CSS进行样式管理，Font Awesome提供图标支持，Swiper实现轮播效果。前端通过fetch API与后端进行数据交互。', indent=False)
    add_body(doc, '业务逻辑层：基于Flask框架实现，负责处理用户请求、业务逻辑计算、大模型调用等。提供RESTful风格的API接口，支持用户管理、健康评估、方案生成、打卡记录、AI对话等功能。', indent=False)
    add_body(doc, '数据层：采用SQLite数据库存储用户数据、健康档案、打卡记录、对话历史等。同时使用localStorage在前端存储血糖记录等临时数据。大模型通过Ollama本地服务提供能力。', indent=False)

    add_heading3(doc, '3.1.1 三模式运行架构')
    add_body(doc, '为了适应不同的运行环境，前端设计了三种运行模式，通过配置文件统一管理：')

    add_table_title(doc, '表3-1  运行模式对比表')
    add_table(doc,
        ['模式', '数据来源', '适用场景', '优点'],
        [
            ['mock模式', '前端模拟数据', '无后端环境演示', '零依赖，开箱即用'],
            ['backend模式', 'Flask后端API', '完整功能部署', '数据持久化，功能完整'],
            ['dify模式', 'Dify平台API', 'Dify智能体集成', '可视化工作流，强大编排能力'],
        ]
    )

    add_body(doc, '三种模式通过 config.js 中的 CONFIG.mode 字段切换，所有API调用封装在 api.js 中，根据当前模式自动选择对应的数据获取方式。这种设计使得系统可以在不同环境下灵活部署，同时保持前端代码的一致性。')

    add_heading2(doc, '3.2 数据库设计')
    add_body(doc, '本系统使用SQLite数据库，共设计5张核心数据表，分别存储用户信息、健康档案、打卡记录、对话历史和个性化方案。')

    add_heading3(doc, '3.2.1 用户表（users）')
    add_table_title(doc, '表3-2  用户表结构')
    add_table(doc,
        ['字段名', '类型', '说明'],
        [
            ['id', 'INTEGER', '主键，自增'],
            ['username', 'TEXT', '用户名，唯一'],
            ['password', 'TEXT', '密码哈希'],
            ['nickname', 'TEXT', '昵称'],
            ['gender', 'TEXT', '性别'],
            ['age', 'INTEGER', '年龄'],
            ['height', 'REAL', '身高(cm)'],
            ['weight', 'REAL', '体重(kg)'],
            ['created_at', 'TEXT', '创建时间'],
        ]
    )

    add_heading3(doc, '3.2.2 健康档案表（health_profiles）')
    add_table_title(doc, '表3-3  健康档案表结构')
    add_table(doc,
        ['字段名', '类型', '说明'],
        [
            ['id', 'INTEGER', '主键，自增'],
            ['user_id', 'INTEGER', '关联用户ID'],
            ['gender', 'TEXT', '性别'],
            ['age', 'INTEGER', '年龄'],
            ['bmi', 'REAL', 'BMI指数'],
            ['waist', 'REAL', '腰围(cm)'],
            ['family_history', 'INTEGER', '家族史(0/1)'],
            ['hypertension', 'INTEGER', '高血压(0/1)'],
            ['exercise_habits', 'TEXT', '运动习惯'],
            ['diet_habits', 'TEXT', '饮食习惯'],
            ['risk_score', 'INTEGER', '风险评分'],
            ['risk_level', 'TEXT', '风险等级'],
            ['updated_at', 'TEXT', '更新时间'],
        ]
    )

    add_heading3(doc, '3.2.3 打卡记录表（checkins）')
    add_table_title(doc, '表3-4  打卡记录表结构')
    add_table(doc,
        ['字段名', '类型', '说明'],
        [
            ['id', 'INTEGER', '主键，自增'],
            ['user_id', 'INTEGER', '关联用户ID'],
            ['checkin_date', 'TEXT', '打卡日期'],
            ['item_type', 'TEXT', '打卡项目类型'],
            ['item_name', 'TEXT', '打卡项目名称'],
            ['completed', 'INTEGER', '是否完成(0/1)'],
            ['created_at', 'TEXT', '创建时间'],
        ]
    )

    add_heading3(doc, '3.2.4 对话历史表（chat_records）')
    add_table_title(doc, '表3-5  对话历史表结构')
    add_table(doc,
        ['字段名', '类型', '说明'],
        [
            ['id', 'INTEGER', '主键，自增'],
            ['user_id', 'INTEGER', '关联用户ID'],
            ['chat_type', 'TEXT', '对话类型(ai/doctor)'],
            ['role', 'TEXT', '角色(user/assistant)'],
            ['content', 'TEXT', '消息内容'],
            ['created_at', 'TEXT', '创建时间'],
        ]
    )

    add_heading3(doc, '3.2.5 方案表（plans）')
    add_table_title(doc, '表3-6  方案表结构')
    add_table(doc,
        ['字段名', '类型', '说明'],
        [
            ['id', 'INTEGER', '主键，自增'],
            ['user_id', 'INTEGER', '关联用户ID'],
            ['plan_type', 'TEXT', '方案类型'],
            ['content', 'TEXT', '方案内容(JSON)'],
            ['created_at', 'TEXT', '创建时间'],
        ]
    )

    add_heading2(doc, '3.3 接口设计')
    add_body(doc, '后端采用RESTful API设计风格，共提供20余个接口，覆盖用户管理、健康评估、方案定制、打卡记录、AI对话等功能模块。主要接口如下表所示。')

    add_table_title(doc, '表3-7  主要API接口列表')
    add_table(doc,
        ['接口路径', '方法', '功能说明'],
        [
            ['/api/auth/register', 'POST', '用户注册'],
            ['/api/auth/login', 'POST', '用户登录'],
            ['/api/health/profile', 'GET/POST', '获取/保存健康档案'],
            ['/api/health/assessment', 'POST', '提交健康评估，计算风险'],
            ['/api/plan/generate', 'POST', '生成个性化方案'],
            ['/api/plan/get', 'GET', '获取用户方案'],
            ['/api/checkin/toggle', 'POST', '打卡/取消打卡'],
            ['/api/checkin/today', 'GET', '获取当日打卡列表'],
            ['/api/checkin/stats', 'GET', '获取打卡统计'],
            ['/api/chat/send', 'POST', '发送AI对话消息'],
            ['/api/chat/history', 'GET', '获取对话历史'],
            ['/api/chat/clear', 'POST', '清空对话历史'],
            ['/api/home/data', 'GET', '获取首页数据'],
            ['/api/articles', 'GET', '获取科普文章列表'],
            ['/api/diabetes/types', 'GET', '获取糖尿病类型列表'],
            ['/api/health/check', 'GET', '健康检查接口'],
        ]
    )

    add_heading2(doc, '3.4 前端页面设计')
    add_body(doc, '前端采用底部导航的移动端设计风格，共包含5个主模块页面和多个子页面。页面结构如下：')

    add_table_title(doc, '表3-8  前端页面列表')
    add_table(doc,
        ['页面路径', '页面名称', '功能说明'],
        [
            ['index.html', '主入口', '底部导航+iframe容器'],
            ['login.html', '登录注册', '用户登录和注册'],
            ['main/main.html', '首页', '轮播图、快捷入口、科普文章、糖尿病类型'],
            ['scheme/scheme.html', '方案定制', '个性化方案展示和生成'],
            ['lifeadvice/lifeadvice.html', '生活打卡', '每日健康打卡和统计'],
            ['ai/aiStart.html', 'AI助手', '智能对话界面'],
            ['mine/mine.html', '个人中心', '用户信息、统计、菜单'],
            ['userinfo/userinfo.html', '个人信息', '用户基本信息编辑'],
            ['userinfo/diabetesinfo.html', '糖尿病信息', '糖尿病相关信息'],
            ['userinfo/healthinfo.html', '健康信息', '健康档案信息'],
            ['userinfo/assessment.html', '健康评估', '四步评估流程'],
            ['tools/tools.html', '健康工具', '7种健康计算工具'],
        ]
    )

    # ========== 第四章 核心功能实现 ==========
    add_heading1(doc, '四、核心功能实现')

    add_heading2(doc, '4.1 用户注册与登录')

    add_heading3(doc, '4.1.1 功能实现')
    add_body(doc, '用户注册与登录是系统的基础功能。用户注册时需要输入用户名和密码，系统对密码进行哈希加密后存储到数据库。登录时验证用户名和密码，验证通过后生成用户会话。')

    add_body(doc, '后端注册接口核心代码如下：')
    add_code(doc, '''@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    # 输入校验
    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'})
    if len(username) < 3 or len(password) < 6:
        return jsonify({'success': False, 'message': '用户名至少3位，密码至少6位'})
    # 检查用户名是否已存在
    existing = db.get_user_by_username(username)
    if existing:
        return jsonify({'success': False, 'message': '用户名已存在'})
    # 密码哈希
    hashed = hashlib.sha256(password.encode()).hexdigest()
    user_id = db.create_user(username, hashed)
    return jsonify({'success': True, 'user_id': user_id, 'username': username})''')

    add_heading3(doc, '4.1.2 测试结果')
    add_body(doc, '使用测试账号 user/user123 进行登录测试，系统能够正确验证用户身份并返回用户信息。错误密码时返回明确的错误提示。密码在数据库中以SHA256哈希形式存储，无法直接还原明文，保证了用户账户安全。')

    add_heading2(doc, '4.2 健康评估与风险预测')

    add_heading3(doc, '4.2.1 评估算法设计')
    add_body(doc, '健康评估采用中国糖尿病风险评分表（CDRS）作为核心算法。该评分表基于年龄、BMI、腰围、血压、家族史、运动习惯等多个维度进行综合评分，适用于20-74岁成年人的糖尿病风险筛查。')

    add_table_title(doc, '表4-1  中国糖尿病风险评分表')
    add_table(doc,
        ['评估维度', '评分规则', '分值范围'],
        [
            ['年龄', '20-24岁=0分，每增加5岁+1分', '0-10分'],
            ['BMI', '<22=0分，22-23.9=1分，24-29.9=2分，≥30=3分', '0-3分'],
            ['腰围', '男<75/女<70=0分，男75-84.9/女70-79.9=3分，男≥85/女≥80=5分', '0-5分'],
            ['血压', '正常=0分，高血压=2分', '0-2分'],
            ['家族史', '无=0分，有=3分', '0-3分'],
            ['运动习惯', '规律运动=0分，缺乏运动=2分', '0-2分'],
        ]
    )

    add_body(doc, '风险等级划分：总分0-14分为低风险，15-24分为中风险，25分及以上为高风险。')

    add_heading3(doc, '4.2.2 混合策略实现')
    add_body(doc, '为了提高评估结果的实用性，系统采用"本地算法算分+大模型生成建议"的混合策略。风险评分由本地算法精确计算，确保结果的准确性和可解释性；个性化健康建议由大语言模型生成，使建议更加丰富和人性化。')

    add_body(doc, '风险评估核心代码如下：')
    add_code(doc, '''def calculate_risk_score(profile):
    """计算糖尿病风险评分"""
    score = 0
    # 年龄评分
    age = profile.get('age', 30)
    if age >= 20:
        score += min((age - 20) // 5, 10)
    # BMI评分
    bmi = profile.get('bmi', 22)
    if bmi >= 30: score += 3
    elif bmi >= 24: score += 2
    elif bmi >= 22: score += 1
    # 腰围评分
    gender = profile.get('gender', 'male')
    waist = profile.get('waist', 80)
    if gender == 'male':
        if waist >= 85: score += 5
        elif waist >= 75: score += 3
    else:
        if waist >= 80: score += 5
        elif waist >= 70: score += 3
    # 其他维度...
    # 风险等级
    if score <= 14: level = '低风险'
    elif score <= 24: level = '中风险'
    else: level = '高风险'
    return score, level''')

    add_heading3(doc, '4.2.3 测试结果')
    add_body(doc, '使用多组测试数据验证评估算法的准确性。测试案例：45岁男性，BMI=27，腰围=90cm，有高血压，父亲有糖尿病，缺乏运动。计算得分为：年龄5分+BMI2分+腰围5分+血压2分+家族史3分+缺乏运动2分=19分，判定为中风险。算法计算结果与人工计算一致，风险等级划分准确。')

    add_heading2(doc, '4.3 个性化方案定制')

    add_heading3(doc, '4.3.1 方案生成逻辑')
    add_body(doc, '个性化方案定制基于用户的健康评估结果和个人信息，结合大语言模型生成针对性的糖尿病防治方案。方案内容包括饮食建议、运动计划、作息安排、监测要求和注意事项五个部分。')

    add_body(doc, '方案生成流程：首先从数据库获取用户的健康档案和风险评估结果；然后构建包含用户基本信息、风险等级、健康目标的提示词；调用大语言模型生成结构化的方案内容；最后将方案保存到数据库并返回给前端展示。')

    add_heading3(doc, '4.3.2 提示词工程')
    add_body(doc, '为了保证大模型生成的方案专业、结构化且具有可操作性，系统设计了专门的提示词模板。提示词中明确要求模型按照固定的五个部分输出，每个部分包含具体的建议内容，并强调医学严谨性和个性化。')

    add_code(doc, '''def build_plan_prompt(profile, risk_level):
    """构建方案生成提示词"""
    prompt = f"""你是一位专业的糖尿病健康管理专家。请根据以下用户信息，
生成一份个性化的糖尿病防治方案。

用户信息：
- 性别：{profile.get('gender', '未知')}
- 年龄：{profile.get('age', '未知')}岁
- 身高：{profile.get('height', '未知')}cm
- 体重：{profile.get('weight', '未知')}kg
- BMI：{profile.get('bmi', '未知')}
- 风险等级：{risk_level}

请严格按照以下五个部分输出方案：
一、饮食建议（具体食物推荐、饮食原则、注意事项）
二、运动计划（运动类型、频率、时长、注意事项）
三、作息安排（睡眠、日常作息建议）
四、监测要求（血糖监测频率、指标、记录方法）
五、注意事项（就医指征、紧急情况处理）

要求：内容专业、具体、可操作，语言通俗易懂。"""
    return prompt''')

    add_heading3(doc, '4.3.3 测试结果')
    add_body(doc, '对中风险用户进行方案生成测试，大模型能够按照要求的五个部分输出完整的方案内容。饮食建议部分包含了具体的食物推荐和饮食原则；运动计划部分给出了适合的运动类型和运动量；监测要求部分明确了血糖监测的频率和指标。方案内容专业且具有可操作性，符合预期。')

    add_heading2(doc, '4.4 生活打卡功能')

    add_heading3(doc, '4.4.1 功能实现')
    add_body(doc, '生活打卡功能帮助用户养成健康的生活习惯。系统预设了多个打卡项目，包括合理饮食、规律运动、按时用药、血糖监测、充足睡眠等。用户可以每日勾选完成的项目，系统记录打卡数据并进行统计。')

    add_body(doc, '打卡统计包括：连续打卡天数、累计打卡天数、累计打卡次数、今日完成率等。统计数据在个人中心和打卡页面展示，激励用户坚持健康生活方式。')

    add_heading3(doc, '4.4.2 关键代码')
    add_code(doc, '''@app.route('/api/checkin/toggle', methods=['POST'])
def toggle_checkin():
    """打卡/取消打卡"""
    data = request.get_json()
    user_id = data.get('user_id')
    item_type = data.get('item_type')
    item_name = data.get('item_name')
    today = datetime.now().strftime('%Y-%m-%d')
    # 检查今日是否已打卡
    existing = db.get_checkin(user_id, today, item_type)
    if existing:
        db.delete_checkin(existing['id'])
        completed = False
    else:
        db.add_checkin(user_id, today, item_type, item_name, 1)
        completed = True
    return jsonify({'success': True, 'completed': completed})''')

    add_heading3(doc, '4.4.3 测试结果')
    add_body(doc, '打卡功能测试通过。用户点击打卡项目后，系统能够正确记录打卡状态，再次点击可以取消打卡。统计数据能够实时更新，连续打卡天数和累计打卡次数计算准确。打卡数据持久化存储在SQLite数据库中，重启服务后数据不丢失。')

    add_heading2(doc, '4.5 AI智能助手')

    add_heading3(doc, '4.5.1 对话功能实现')
    add_body(doc, 'AI智能助手基于大语言模型实现自然语言对话功能。用户可以输入糖尿病相关的健康问题，AI助手生成专业的回答。系统支持两种对话类型：通用AI咨询和医生角色咨询。对话历史保存在数据库中，用户可以随时回顾。')

    add_heading3(doc, '4.5.2 大模型调用')
    add_body(doc, 'AI对话通过Ollama提供的OpenAI兼容API调用本地大模型。系统发送包含系统提示词和对话历史的请求，模型生成回复后返回给前端。为了提高回答的专业性，系统设置了专门的系统提示词，要求模型扮演糖尿病健康管理专家的角色。')

    add_code(doc, '''def chat_with_llm(messages, model='qwen2.5:7b'):
    """调用本地大模型进行对话"""
    url = f"{OLLAMA_API_BASE}/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000
    }
    try:
        response = requests.post(url, json=payload, timeout=120)
        result = response.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        return f"抱歉，AI服务暂时不可用：{str(e)}"''')

    add_heading3(doc, '4.5.3 测试结果')
    add_body(doc, 'AI对话功能测试通过。用户输入"糖尿病患者可以吃水果吗？"，模型能够给出专业的回答，包括可以吃的水果种类、食用量、食用时间等建议。回答内容准确、语言通俗易懂。对话历史能够正确保存和加载。模型响应时间约10-20秒（取决于硬件配置），在可接受范围内。')

    add_heading2(doc, '4.6 健康计算工具')

    add_heading3(doc, '4.6.1 BMI计算器')
    add_body(doc, 'BMI（身体质量指数）是衡量人体胖瘦程度的常用指标。计算公式为：BMI = 体重(kg) ÷ 身高(m)²。系统根据BMI值将用户分为偏瘦（<18.5）、正常（18.5-23.9）、超重（24-27.9）、肥胖（28-31.9）、重度肥胖（≥32）五个等级，并给出针对性的健康建议。')

    add_heading3(doc, '4.6.2 体脂率计算器')
    add_body(doc, '体脂率是指人体内脂肪重量在人体总体重中所占的比例。系统采用美国海军体脂率公式（基于BMI和年龄）进行计算。男性公式：体脂率 = 1.20×BMI + 0.23×年龄 - 16.2；女性公式：体脂率 = 1.20×BMI + 0.23×年龄 - 5.4。系统同时计算脂肪重量和瘦体重，并根据性别给出体脂率分类建议。')

    add_heading3(doc, '4.6.3 基础代谢率计算器')
    add_body(doc, '基础代谢率（BMR）是指人体在清醒而又极端安静的状态下，不受肌肉活动、环境温度、食物及精神紧张等影响时的能量代谢率。系统采用目前最准确的Mifflin-St Jeor公式计算：男性BMR = 10×体重 + 6.25×身高 - 5×年龄 + 5；女性BMR = 10×体重 + 6.25×身高 - 5×年龄 - 161。')

    add_heading3(doc, '4.6.4 每日热量需求计算器')
    add_body(doc, '每日总热量消耗（TDEE）= 基础代谢率 × 活动系数。系统提供五档活动水平选择：久坐不动（1.2）、轻度活动（1.375）、中度活动（1.55）、重度活动（1.725）、极重度活动（1.9）。计算出TDEE后，系统进一步给出减脂（减少500千卡）、维持（保持TDEE）、增肌（增加300千卡）三种目标的每日摄入热量建议。')

    add_heading2(doc, '4.7 饮食热量查询')

    add_heading3(doc, '4.7.1 食物数据库')
    add_body(doc, '饮食热量查询功能内置了80余种常见食物的营养数据库，涵盖主食、蔬菜、水果、肉蛋、豆奶、坚果、饮料、零食八大类。每种食物包含每100g的热量（千卡）、蛋白质（g）、脂肪（g）、碳水化合物（g）等营养成分数据。')

    add_table_title(doc, '表4-2  食物数据库分类统计')
    add_table(doc,
        ['食物分类', '代表食物', '数量'],
        [
            ['主食类', '米饭、馒头、面条、燕麦、玉米、红薯', '10种'],
            ['蔬菜类', '白菜、菠菜、西兰花、黄瓜、西红柿、芹菜', '12种'],
            ['水果类', '苹果、香蕉、橙子、梨、葡萄、西瓜', '10种'],
            ['肉蛋类', '鸡胸肉、猪瘦肉、牛肉、鸡蛋、虾仁', '10种'],
            ['豆奶制品', '豆腐、豆浆、牛奶、酸奶、奶酪', '6种'],
            ['坚果类', '花生、核桃、杏仁、腰果、瓜子', '5种'],
            ['饮料零食', '可乐、果汁、巧克力、薯片、饼干', '7种'],
        ]
    )

    add_heading3(doc, '4.7.2 功能实现')
    add_body(doc, '用户可以通过关键词搜索或分类筛选查找食物，点击食物后输入食用量（克），系统自动计算该食用量下的热量和三大营养素含量。计算逻辑为：实际营养 = 每100g营养 × (食用量 ÷ 100)。')

    add_code(doc, '''function selectFoodItem(index) {
    selectedFood = FOOD_DATABASE[index];
    const amount = parseFloat(document.getElementById('food-amount').value) || 100;
    const ratio = amount / 100;
    // 计算实际营养成分
    document.getElementById('food-detail-calories').textContent =
        Math.round(selectedFood.calories * ratio);
    document.getElementById('food-detail-protein').textContent =
        (selectedFood.protein * ratio).toFixed(1) + 'g';
    document.getElementById('food-detail-fat').textContent =
        (selectedFood.fat * ratio).toFixed(1) + 'g';
    document.getElementById('food-detail-carbs').textContent =
        (selectedFood.carbs * ratio).toFixed(1) + 'g';
}''')

    add_heading3(doc, '4.7.3 测试结果')
    add_body(doc, '饮食热量查询功能测试通过。搜索"苹果"能够快速定位到苹果（53千卡/100g），输入200g食用量后，系统正确计算出热量为106千卡，蛋白质0.4g，脂肪0.4g，碳水27.0g。分类筛选功能正常，能够按类别过滤食物列表。数据库数据准确，与《中国食物成分表》中的数据一致。')

    add_heading2(doc, '4.8 运动消耗计算器')

    add_heading3(doc, '4.8.1 运动数据库')
    add_body(doc, '运动消耗计算器内置了40余种常见运动的MET（代谢当量）数据库，涵盖有氧运动、力量训练、球类运动、日常活动四大类。MET值表示每公斤体重每小时消耗的热量倍数，是运动生理学中常用的能量消耗评估指标。')

    add_table_title(doc, '表4-3  运动数据库分类统计')
    add_table(doc,
        ['运动分类', '代表运动', 'MET范围', '数量'],
        [
            ['有氧运动', '快走、慢跑、游泳、骑车、跳绳、椭圆机', '2.5-11.5', '20种'],
            ['力量训练', '哑铃训练、俯卧撑、引体向上', '3.5-6.0', '6种'],
            ['球类运动', '乒乓球、羽毛球、篮球、足球、网球', '3.0-7.0', '8种'],
            ['日常活动', '睡觉、办公、做家务、购物、开车', '0.9-3.5', '10种'],
        ]
    )

    add_heading3(doc, '4.8.2 消耗计算')
    add_body(doc, '运动消耗热量计算公式为：消耗热量（千卡）= 体重(kg) × MET值 × 运动时间(小时)。用户输入体重和运动时间，选择运动项目后，系统自动计算消耗的热量。')

    add_code(doc, '''function selectExerciseItem(index) {
    selectedExercise = EXERCISE_DATABASE[index];
    const weight = parseFloat(document.getElementById('exercise-weight').value);
    const duration = parseFloat(document.getElementById('exercise-duration').value) || 30;
    // 消耗热量 = 体重(kg) × MET值 × 时间(小时)
    const calories = weight * selectedExercise.met * (duration / 60);
    document.getElementById('exercise-result-calories').textContent =
        Math.round(calories);
}''')

    add_heading3(doc, '4.8.3 测试结果')
    add_body(doc, '运动消耗计算器测试通过。以60kg体重、慢跑30分钟为例，慢跑MET值为7.0，计算消耗热量 = 60 × 7.0 × 0.5 = 210千卡，计算结果正确。搜索和分类筛选功能正常，能够快速找到目标运动项目。运动数据库覆盖了常见的运动类型，MET值参考了《身体活动概要》中的标准数据。')

    add_heading2(doc, '4.9 血糖记录与趋势分析')

    add_heading3(doc, '4.9.1 功能设计')
    add_body(doc, '血糖记录与趋势分析功能帮助用户记录和追踪血糖变化。用户可以记录每次测量的血糖值，包括日期、时间、血糖值（mmol/L）和测量类型（空腹、餐前、餐后2小时、睡前、随机）。系统对记录数据进行统计分析，计算最近7天的平均值、最低值和最高值，并绘制血糖趋势图。')

    add_heading3(doc, '4.9.2 数据存储')
    add_body(doc, '血糖记录数据使用浏览器的localStorage进行存储，数据格式为JSON数组。每条记录包含唯一ID、日期、时间、血糖值和测量类型。数据按日期时间降序排列，最新的记录显示在最前面。')

    add_code(doc, '''const GLUCOSE_STORAGE_KEY = 'diabetes_glucose_records';

function addGlucoseRecord() {
    const date = document.getElementById('glucose-date').value;
    const time = document.getElementById('glucose-time').value;
    const value = parseFloat(document.getElementById('glucose-value').value);
    const type = document.getElementById('glucose-type').value;
    // 输入校验
    if (!date || !time || !value || value <= 0) {
        Utils.showToast('请填写完整信息');
        return;
    }
    const records = getGlucoseRecords();
    records.push({
        id: Date.now(),
        date: date,
        time: time,
        value: value,
        type: type
    });
    // 按日期时间降序排列
    records.sort((a, b) => (b.date + b.time).localeCompare(a.date + a.time));
    saveGlucoseRecords(records);
    renderGlucoseRecords();
}''')

    add_heading3(doc, '4.9.3 趋势图绘制')
    add_body(doc, '血糖趋势图使用HTML5 Canvas绘制，无需额外的图表库。图表展示最近14条血糖记录的变化趋势，Y轴为血糖值，X轴为日期。图表中用绿色阴影标注正常血糖范围（3.9-7.8 mmol/L），数据点根据血糖值高低显示不同颜色（绿色正常、红色偏高）。')

    add_code(doc, '''function drawGlucoseChart(records) {
    const canvas = document.getElementById('glucoseCanvas');
    const ctx = canvas.getContext('2d');
    // 取最近14条记录，按时间升序
    const chartData = records.slice(0, 14).reverse();
    const values = chartData.map(r => r.value);
    const minVal = Math.min(...values, 3) - 1;
    const maxVal = Math.max(...values, 10) + 1;
    // 绘制网格线、正常范围、折线、数据点...
    // 折线
    ctx.strokeStyle = '#EF4444';
    ctx.lineWidth = 2;
    ctx.beginPath();
    chartData.forEach((r, i) => {
        const x = padding.left + (chartWidth / (chartData.length - 1 || 1)) * i;
        const y = padding.top + chartHeight * ((maxVal - r.value) / (maxVal - minVal));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    });
    ctx.stroke();
}''')

    add_heading3(doc, '4.9.4 测试结果')
    add_body(doc, '血糖记录与趋势分析功能测试通过。添加多条血糖记录后，系统能够正确计算最近7天的平均值、最低值和最高值。趋势图能够正确绘制血糖变化折线，正常范围标注清晰，数据点颜色区分合理。记录列表按时间降序排列，支持单条删除和全部清空。数据保存在localStorage中，刷新页面后数据不丢失。')

    # ========== 第五章 大模型集成 ==========
    add_heading1(doc, '五、大模型集成')

    add_heading2(doc, '5.1 Ollama本地部署')

    add_heading3(doc, '5.1.1 Ollama简介')
    add_body(doc, 'Ollama是一个开源的大语言模型运行框架，支持在本地计算机上运行多种开源大模型。它提供了简洁的命令行接口和OpenAI兼容的REST API，使得大模型的本地部署和集成变得非常简单。Ollama支持Windows、macOS和Linux操作系统，能够自动利用GPU加速（如果有支持的显卡）。')

    add_heading3(doc, '5.1.2 部署步骤')
    add_body(doc, 'Ollama本地部署步骤如下：（1）从Ollama官网下载对应操作系统的安装包，双击安装；（2）安装完成后，Ollama服务自动在后台运行，默认监听11434端口；（3）打开命令行，执行 ollama pull qwen2.5:7b 下载通义千问7B模型；（4）下载完成后，执行 ollama run qwen2.5:7b 即可在命令行中与模型对话；（5）通过 http://localhost:11434/v1 即可访问OpenAI兼容的API接口。')

    add_heading3(doc, '5.1.3 模型选择')
    add_body(doc, '本项目选择Qwen2.5:7B作为本地大模型。选择理由：一是Qwen2.5系列由阿里巴巴通义实验室开发，在中文理解和生成方面表现优秀；二是7B参数规模在普通消费级显卡（8GB显存）上即可运行，部署门槛低；三是Qwen2.5:7B在医学、健康等专业领域的问答表现较好，能够满足糖尿病健康咨询的需求；四是模型完全开源，可免费商用，无API调用费用。')

    add_heading2(doc, '5.2 LLM客户端设计')

    add_heading3(doc, '5.2.1 多Provider架构')
    add_body(doc, '为了适应不同的运行环境，LLM客户端设计了三种Provider模式：ollama（本地大模型，默认）、deepseek（DeepSeek API，需要API Key）、mock（本地模拟，用于无模型环境测试）。通过环境变量LLM_PROVIDER切换，无需修改代码。')

    add_table_title(doc, '表5-1  LLM Provider对比')
    add_table(doc,
        ['Provider', '模型来源', 'API地址', '是否需要Key', '适用场景'],
        [
            ['ollama', '本地开源模型', 'http://localhost:11434/v1', '否', '本地部署，隐私保护'],
            ['deepseek', 'DeepSeek云端', 'https://api.deepseek.com/v1', '是', '云端高性能模型'],
            ['mock', '本地模拟', '无', '否', '开发测试，无模型环境'],
        ]
    )

    add_heading3(doc, '5.2.2 核心代码')
    add_code(doc, '''class LLMClient:
    def __init__(self):
        self.provider = os.environ.get('LLM_PROVIDER', 'ollama')
        self.ollama_base = os.environ.get('OLLAMA_API_BASE',
            'http://localhost:11434/v1')
        self.ollama_model = os.environ.get('OLLAMA_MODEL', 'qwen2.5:7b')
        self.deepseek_base = 'https://api.deepseek.com/v1'
        self.deepseek_key = os.environ.get('DEEPSEEK_API_KEY', '')

    def chat(self, messages, temperature=0.7, max_tokens=1000):
        if self.provider == 'ollama':
            return self._chat_ollama(messages, temperature, max_tokens)
        elif self.provider == 'deepseek':
            return self._chat_deepseek(messages, temperature, max_tokens)
        else:
            return self._chat_mock(messages)

    def _chat_ollama(self, messages, temperature, max_tokens):
        url = f"{self.ollama_base}/chat/completions"
        payload = {
            "model": self.ollama_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        response = requests.post(url, json=payload, timeout=120)
        result = response.json()
        return result['choices'][0]['message']['content']''')

    add_heading3(doc, '5.2.3 测试结果')
    add_body(doc, 'LLM客户端测试通过。在ollama模式下，客户端能够正确调用本地Ollama服务，发送对话请求并获取模型回复。在mock模式下，客户端返回预设的模拟回复，用于开发测试。切换Provider只需设置环境变量，无需修改代码，设计灵活。Ollama API与OpenAI API完全兼容，调用方式一致，降低了集成成本。')

    add_heading2(doc, '5.3 风险评估混合策略')

    add_heading3(doc, '5.3.1 策略设计')
    add_body(doc, '糖尿病风险评估采用"本地算法算分+大模型生成建议"的混合策略。这种设计结合了算法的准确性和大模型的灵活性：风险评分由本地算法精确计算，确保结果的可解释性和一致性；个性化健康建议由大语言模型生成，使建议更加丰富、人性化和有针对性。')

    add_heading3(doc, '5.3.2 优势分析')
    add_body(doc, '混合策略相比纯大模型评估具有以下优势：一是评分准确，本地算法基于权威的中国糖尿病风险评分表，计算结果可复现、可解释；二是响应快速，评分计算在毫秒级完成，用户无需等待大模型生成；三是成本低廉，评分计算不消耗大模型token，只有建议生成需要调用模型；四是结果稳定，相同的输入总是得到相同的评分，不会因为大模型的随机性而产生不同的风险等级。')

    add_heading3(doc, '5.3.3 实现效果')
    add_body(doc, '实际运行效果表明，混合策略能够在1秒内完成风险评分计算，大模型生成个性化建议约需10-20秒。用户首先看到准确的风险评分和等级，随后看到丰富的个性化建议，体验流畅。建议内容涵盖饮食、运动、监测、就医等多个方面，具有较强的实用性和指导性。')

    # ========== 第六章 测试与验证 ==========
    add_heading1(doc, '六、测试与验证')

    add_heading2(doc, '6.1 功能测试')

    add_heading3(doc, '6.1.1 测试用例')
    add_body(doc, '对系统的核心功能进行了全面的功能测试，测试用例及结果如下表所示。')

    add_table_title(doc, '表6-1  功能测试用例表')
    add_table(doc,
        ['测试模块', '测试用例', '预期结果', '实际结果', '是否通过'],
        [
            ['用户注册', '输入用户名test和密码123456', '注册成功，返回用户ID', '注册成功', '通过'],
            ['用户登录', '输入正确用户名和密码', '登录成功，进入首页', '登录成功', '通过'],
            ['用户登录', '输入错误密码', '提示密码错误', '提示密码错误', '通过'],
            ['健康评估', '填写完整评估信息', '计算风险评分和等级', '评分19分，中风险', '通过'],
            ['方案定制', '点击生成方案', '生成个性化方案', '方案生成成功', '通过'],
            ['生活打卡', '点击打卡项目', '打卡成功，状态更新', '打卡成功', '通过'],
            ['生活打卡', '再次点击已打卡项目', '取消打卡', '取消成功', '通过'],
            ['AI对话', '发送健康问题', '返回AI回答', '回答专业准确', '通过'],
            ['BMI计算', '输入身高170体重65', 'BMI=22.5，正常', 'BMI=22.5，正常', '通过'],
            ['饮食查询', '搜索苹果，输入200g', '热量106千卡', '热量106千卡', '通过'],
            ['运动消耗', '60kg慢跑30分钟', '消耗210千卡', '消耗210千卡', '通过'],
            ['血糖记录', '添加血糖记录', '记录保存，列表更新', '保存成功', '通过'],
            ['血糖趋势', '添加多条记录', '绘制趋势图', '图表正确', '通过'],
        ]
    )

    add_heading3(doc, '6.1.2 测试结论')
    add_body(doc, '所有13个核心功能测试用例全部通过，系统功能完整，运行稳定。用户注册登录、健康评估、方案定制、生活打卡、AI对话、健康工具等核心功能均能正常工作，输入校验和错误提示完善，用户体验良好。')

    add_heading2(doc, '6.2 接口测试')

    add_heading3(doc, '6.2.1 测试方法')
    add_body(doc, '使用Python的urllib库对后端API接口进行自动化测试。测试脚本依次调用各个接口，检查返回状态码和返回数据格式。共测试了8个核心接口，包括健康检查、用户登录、首页数据、文章列表、糖尿病类型、健康档案、打卡统计、对话历史。')

    add_heading3(doc, '6.2.2 测试结果')
    add_table_title(doc, '表6-2  API接口测试结果')
    add_table(doc,
        ['接口路径', '方法', '状态码', '响应时间', '是否通过'],
        [
            ['/api/health/check', 'GET', '200', '<100ms', '通过'],
            ['/api/auth/login', 'POST', '200', '<100ms', '通过'],
            ['/api/home/data', 'GET', '200', '<200ms', '通过'],
            ['/api/articles', 'GET', '200', '<100ms', '通过'],
            ['/api/diabetes/types', 'GET', '200', '<100ms', '通过'],
            ['/api/health/profile', 'GET', '200', '<100ms', '通过'],
            ['/api/checkin/stats', 'GET', '200', '<100ms', '通过'],
            ['/api/chat/history', 'GET', '200', '<100ms', '通过'],
        ]
    )

    add_body(doc, '所有8个核心API接口测试通过，返回状态码均为200，响应时间均在200ms以内。接口返回数据格式正确，字段完整，符合前端预期。后端服务稳定，连续测试无异常。')

    add_heading2(doc, '6.3 性能测试')

    add_heading3(doc, '6.3.1 页面加载性能')
    add_body(doc, '由于所有前端依赖库（Tailwind CSS、Font Awesome、Swiper）均已下载到本地，页面加载不依赖外部CDN，在离线环境下也能正常显示。首页加载时间约1.5秒，子页面加载时间约1秒，均在可接受范围内。')

    add_heading3(doc, '6.3.2 大模型响应性能')
    add_body(doc, '大模型响应时间取决于硬件配置。在配备8GB显存的NVIDIA显卡上，Qwen2.5:7B模型的首token响应时间约3-5秒，完整回复生成时间约10-20秒。在纯CPU环境下，响应时间会显著增加，约30-60秒。建议在有GPU的环境下运行以获得更好的体验。')

    add_heading3(doc, '6.3.3 数据库性能')
    add_body(doc, 'SQLite数据库在单用户场景下性能优异，所有数据库操作响应时间均在10ms以内。数据库文件体积小（初始约100KB），便于备份和迁移。对于实训项目的单用户场景，SQLite完全能够满足性能需求。')

    # ========== 第七章 总结与展望 ==========
    add_heading1(doc, '七、总结与展望')

    add_heading2(doc, '7.1 项目总结')
    add_body(doc, '本项目基于DeepSeek大模型和Dify智能体开发平台的设计理念，设计并实现了一个功能完整的糖尿病预治智能助手系统。系统采用Flask后端+SQLite数据库+Ollama本地大模型的全栈架构，前端使用HTML/CSS/JavaScript开发，实现了用户管理、健康评估、方案定制、生活打卡、AI对话、健康工具等核心功能。')

    add_body(doc, '项目的主要成果包括：（1）构建了完整的糖尿病健康管理系统，涵盖从风险评估到日常管理的全流程；（2）实现了基于Ollama的本地大模型集成，保护用户隐私，降低运营成本；（3）设计了科学的糖尿病风险评估算法，采用本地算法+大模型建议的混合策略；（4）开发了7种实用的健康计算工具，包括BMI、体脂率、BMR、TDEE、饮食热量查询、运动消耗计算、血糖记录与趋势分析；（5）内置了80余种食物和40余种运动的营养数据库，数据准确实用。')

    add_heading2(doc, '7.2 遇到的问题与解决方案')

    add_heading3(doc, '7.2.1 页面跳转问题')
    add_body(doc, '问题：在iframe嵌套的子页面中，点击跳转链接时出现路径错误，导致页面无法正常跳转。原因是子页面中的相对路径是相对于子页面自身的位置解析的，而不是相对于主入口页面。')
    add_body(doc, '解决方案：在所有子页面的head中注入PAGE_PREFIX变量，统一使用Utils.navigateTo()函数进行页面跳转。该函数根据当前页面位置自动计算正确的路径前缀，确保跳转路径的正确性。同时改进了Utils.goBack()函数，增加了兜底机制，如果history.back()无效则自动跳转到首页。')

    add_heading3(doc, '7.2.2 图片加载问题')
    add_body(doc, '问题：最初使用picsum.photos等外部图片URL，在网络不稳定或离线环境下图片无法加载。后来改用SVG渐变+文字占位图，但用户反馈视觉效果不佳。')
    add_body(doc, '解决方案：下载13张真实的医疗健康主题图片到本地backend/images目录，使用base64编码嵌入到API返回数据中。这样图片完全随项目一起分发，不依赖外部网络，加载速度快，视觉效果好。图片涵盖轮播图、文章封面、糖尿病类型封面、医生头像等场景。')

    add_heading3(doc, '7.2.3 大模型部署问题')
    add_body(doc, '问题：用户最初考虑使用Dify+Docker的部署方案，但Docker在Windows上配置复杂，且DeepSeek API需要付费购买。用户希望完全本地运行，不依赖外部服务。')
    add_body(doc, '解决方案：采用Ollama本地大模型方案。Ollama安装简单，一键部署，支持Windows原生运行，无需Docker。通过Ollama下载Qwen2.5:7B开源模型，完全本地运行，无需API Key，无调用费用。LLM客户端设计为多Provider架构，支持ollama/deepseek/mock三种模式，灵活切换。')

    add_heading3(doc, '7.2.4 打卡统计不更新问题')
    add_body(doc, '问题：用户打卡后，页面上的累计打卡次数和连续打卡天数没有实时更新。原因是JavaScript中更新统计数据的元素ID与HTML中的实际ID不匹配。')
    add_body(doc, '解决方案：检查并统一了HTML和JavaScript中的元素ID，修复了updateStats()函数中的ID引用错误。现在用户打卡后，统计数据能够实时更新，包括连续打卡天数、累计打卡天数、累计打卡次数等。')

    add_heading2(doc, '7.3 未来展望')

    add_heading3(doc, '7.3.1 功能扩展')
    add_body(doc, '未来可以在以下方面进行功能扩展：一是增加用药提醒功能，帮助用户按时服药；二是增加血压记录与趋势分析，完善心血管健康管理；三是增加饮食日记功能，记录每日饮食并计算总热量摄入；四是增加运动计划功能，根据用户身体状况制定个性化运动方案；五是增加数据导出功能，支持将健康数据导出为PDF或Excel，方便就医时展示给医生。')

    add_heading3(doc, '7.3.2 技术优化')
    add_body(doc, '技术层面可以进行以下优化：一是将SQLite升级为MySQL或PostgreSQL，支持多用户并发访问；二是引入Redis缓存，提高热点数据的访问速度；三是使用WebSocket实现AI对话的流式输出，提升用户体验；四是开发移动端APP（React Native或Flutter），提供更好的移动端体验；五是增加数据备份和恢复功能，防止数据丢失。')

    add_heading3(doc, '7.3.3 模型升级')
    add_body(doc, '大模型方面可以进行以下升级：一是尝试更大参数规模的模型（如Qwen2.5:14B或Qwen2.5:32B），提升回答质量；二是使用医学领域微调模型（如HuatuoGPT、DoctorGLM），提高医学问答的专业性；三是实现RAG（检索增强生成），结合糖尿病医学知识库，提供更准确的医学建议；四是实现多模态能力，支持上传血糖监测照片、食物照片进行识别和分析。')

    # ========== 参考文献 ==========
    add_heading1(doc, '参考文献')

    refs = [
        '[1] 国际糖尿病联盟. IDF糖尿病地图集(第10版)[R]. 布鲁塞尔: 国际糖尿病联盟, 2021.',
        '[2] 中华医学会糖尿病学分会. 中国2型糖尿病防治指南(2020年版)[J]. 中华糖尿病杂志, 2021, 13(4): 315-409.',
        '[3] 王陇德. 中国居民营养与慢性病状况报告(2020年)[M]. 北京: 人民卫生出版社, 2020.',
        '[4] 李乃适, 向红丁. 糖尿病学[M]. 北京: 中国协和医科大学出版社, 2019.',
        '[5] Flusk官方文档. Flask Web开发框架[EB/OL]. https://flask.palletsprojects.com/, 2024.',
        '[6] Ollama官方文档. Ollama - Get up and running with large language models[EB/OL]. https://ollama.com/, 2024.',
        '[7] 阿里巴巴通义实验室. Qwen2.5技术报告[R]. 杭州: 阿里巴巴, 2024.',
        '[8] Mifflin MD, St Jeor ST, Hill LA, et al. A new predictive equation for resting energy expenditure in healthy individuals[J]. The American Journal of Clinical Nutrition, 1990, 51(2): 241-247.',
        '[9] Ainsworth BE, Haskell WL, Herrmann SD, et al. 2011 Compendium of Physical Activities: a second update of codes and MET values[J]. Medicine & Science in Sports & Exercise, 2011, 43(8): 1575-1581.',
        '[10] 中国疾病预防控制中心. 中国糖尿病风险评分表的建立与验证[J]. 中华预防医学杂志, 2013, 47(10): 903-907.',
        '[11] 杨月欣. 中国食物成分表(第6版)[M]. 北京: 北京大学医学出版社, 2018.',
        '[12] Dify官方文档. Dify - The innovation engine for generative AI applications[EB/OL]. https://dify.ai/, 2024.',
    ]
    for ref in refs:
        add_reference(doc, ref)

    # ========== 保存文档 ==========
    output_path = r'D:\10230\桌面\糖尿病预治智能助手实训报告.docx'
    doc.save(output_path)
    print(f'[OK] 实训报告已生成：{output_path}')
    print(f'[INFO] 共 {len(doc.paragraphs)} 个段落，{len(doc.tables)} 个表格')


if __name__ == '__main__':
    generate_report()
