from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)

DATABASE = 'users.db'

def init_db():
    """データベースの初期化とサンプルデータの挿入"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # テーブルの作成
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    # サンプルデータの挿入（既存データがない場合のみ）
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        sample_users = [
            ('admin', 'admin123', 'admin@example.com', 'admin'),
            ('john_doe', 'password123', 'john@example.com', 'user'),
            ('alice', 'alice2023', 'alice@example.com', 'user'),
            ('bob', 'bobsecure', 'bob@example.com', 'user'),
            ('secret_user', 'topsecret', 'secret@example.com', 'admin')
        ]
        cursor.executemany(
            'INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
            sample_users
        )
    
    conn.commit()
    conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    """
    脆弱なログインエンドポイント（SQL Injection可能）
    """
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # 意図的に脆弱なSQLクエリ（SQL Injectionのデモ用）
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    
    try:
        cursor.execute(query)
        result = cursor.fetchall()
        
        # クエリと結果をレスポンスに含める
        response = {
            'success': len(result) > 0,
            'query': query,
            'result_count': len(result),
            'users': []
        }
        
        if result:
            for row in result:
                response['users'].append({
                    'id': row[0],
                    'username': row[1],
                    'password': row[2],
                    'email': row[3],
                    'role': row[4]
                })
        
        conn.close()
        return jsonify(response), 200
        
    except sqlite3.Error as e:
        conn.close()
        return jsonify({
            'success': False,
            'error': str(e),
            'query': query
        }), 400

@app.route('/api/health', methods=['GET'])
def health():
    """ヘルスチェックエンドポイント"""
    return jsonify({'status': 'ok'}), 200

if __name__ == '__main__':
    # データベースの初期化
    if not os.path.exists(DATABASE):
        print("データベースを初期化しています...")
        init_db()
        print("初期化完了!")
    
    print("=" * 60)
    print("SQL Injection デモサーバーが起動しました")
    print("警告: このアプリケーションは教育目的のデモです")
    print("実際の本番環境では絶対に使用しないでください")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=8000, debug=True)
