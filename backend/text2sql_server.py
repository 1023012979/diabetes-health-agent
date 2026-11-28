"""
独立的 Text2SQL 只读查询服务
用于 Dify 工作流调用
仅允许 SELECT/SHOW/DESCRIBE/EXPLAIN，禁止写操作
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import os
import re

app = Flask(__name__)
CORS(app)

# 数据库配置（敏感信息从环境变量读取，勿在代码中硬编码）
DB_CONFIG = {
    'host': os.environ.get('MYSQL_HOST', '127.0.0.1'),
    'port': int(os.environ.get('MYSQL_PORT', 3306)),
    'user': os.environ.get('MYSQL_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD', ''),
    'database': os.environ.get('MYSQL_DB', 'diabetes_assistant'),
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.Cursor,  # 用默认元组游标
}

READONLY_KEYWORDS = {'select', 'show', 'describe', 'explain', 'with'}

def strip_sql_comments(sql):
    """去掉 SQL 开头的注释"""
    lines = sql.strip().split('\n')
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('--') or stripped.startswith('#'):
            continue
        cleaned.append(line)
    return '\n'.join(cleaned).strip()

@app.route('/api/text2sql/query', methods=['POST'])
def text2sql_query():
    """执行只读 SQL 查询"""
    body = request.get_json(silent=True) or {}
    sql = (body.get('sql') or '').strip()

    if not sql:
        return jsonify({'success': False, 'message': '缺少 sql 参数'}), 400

    cleaned = strip_sql_comments(sql)
    first_word = cleaned.split()[0].lower() if cleaned.split() else ''

    if first_word not in READONLY_KEYWORDS:
        return jsonify({
            'success': False,
            'message': f'仅允许只读查询（SELECT/SHOW/DESCRIBE/EXPLAIN），收到: {first_word or "空语句"}'
        }), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(cleaned)
        rows = cursor.fetchmany(200)
        columns = [desc[0] for desc in (cursor.description or [])]

        def serialize(v):
            if hasattr(v, 'isoformat'):
                return v.isoformat()
            return v

        result_rows = [[serialize(cell) for cell in row] for row in rows]
        cursor.close()
        conn.close()

        return jsonify({
            'success': True,
            'data': {
                'columns': columns,
                'rows': result_rows,
                'count': len(result_rows)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'SQL 执行失败: {e}'}), 400

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'text2sql'})

if __name__ == '__main__':
    print('=' * 50)
    print('Text2SQL 只读查询服务')
    print('数据库: MySQL (127.0.0.1:3306/diabetes_assistant)')
    print('访问地址: http://0.0.0.0:5000')
    print('=' * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)
