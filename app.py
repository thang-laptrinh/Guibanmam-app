from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Database setup
DATABASE = 'confession.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        conn = get_db()
        c = conn.cursor()
        
        # Bảng cho lịch hẹn
        c.execute('''CREATE TABLE IF NOT EXISTS dates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chosen_date TEXT NOT NULL,
            password_used TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Bảng cho tin nhắn của Mắm
        c.execute('''CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            password_used TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        conn.commit()
        conn.close()

init_db()

# Authentication passwords
PASSWORD_MAMINAM = "15/8"  # Mắm dùng
PASSWORD_TEST = "21/10"      # Test - sẽ tắt khi có lệnh

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

# API: Kiểm tra password
@app.route('/api/verify-password', methods=['POST'])
def verify_password():
    data = request.json
    password = data.get('password', '')
    
    if password == PASSWORD_MAMINAM or password == PASSWORD_TEST:
        return jsonify({'success': True, 'message': 'Password đúng rồi!'})
    else:
        return jsonify({'success': False, 'message': 'Password sai rồi, thử lại nha! 🔐'}), 401

# API: Lưu lịch hẹn
@app.route('/api/save-date', methods=['POST'])
def save_date():
    data = request.json
    password = data.get('password', '')
    chosen_date = data.get('date', '')
    
    # Kiểm tra password
    if password != PASSWORD_MAMINAM and password != PASSWORD_TEST:
        return jsonify({'success': False, 'message': 'Password sai!'}), 401
    
    if not chosen_date:
        return jsonify({'success': False, 'message': 'Chọn ngày đi nha!'}), 400
    
    try:
        conn = get_db()
        c = conn.cursor()
        c.execute('INSERT INTO dates (chosen_date, password_used) VALUES (?, ?)',
                  (chosen_date, password))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Đã lưu ngày hẹn rồi! 💕'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Lỗi: {str(e)}'}), 500

# API: Lưu tin nhắn của Mắm
@app.route('/api/save-message', methods=['POST'])
def save_message():
    data = request.json
    password = data.get('password', '')
    message = data.get('message', '')
    
    # Kiểm tra password
    if password != PASSWORD_MAMINAM and password != PASSWORD_TEST:
        return jsonify({'success': False, 'message': 'Password sai!'}), 401
    
    if not message or len(message.strip()) == 0:
        return jsonify({'success': False, 'message': 'Nhập tin nhắn đi nha!'}), 400
    
    if len(message) > 500:
        return jsonify({'success': False, 'message': 'Tin nhắn quá dài (tối đa 500 ký tự)'}), 400
    
    try:
        conn = get_db()
        c = conn.cursor()
        c.execute('INSERT INTO messages (message, password_used) VALUES (?, ?)',
                  (message, password))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Đã lưu tin nhắn rồi! 💌'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Lỗi: {str(e)}'}), 500

# API: Lấy dữ liệu (chỉ admin - password 21/10)
@app.route('/api/get-data', methods=['POST'])
def get_data():
    data = request.json
    password = data.get('password', '')
    
    # Chỉ admin mới xem được (password 21/10)
    if password != PASSWORD_TEST:
        return jsonify({'success': False, 'message': 'Không có quyền!'}), 401
    
    try:
        conn = get_db()
        c = conn.cursor()
        
        # Lấy lịch hẹn
        c.execute('SELECT * FROM dates ORDER BY created_at DESC')
        dates = [dict(row) for row in c.fetchall()]
        
        # Lấy tin nhắn
        c.execute('SELECT * FROM messages ORDER BY created_at DESC')
        messages = [dict(row) for row in c.fetchall()]
        
        conn.close()
        
        return jsonify({
            'success': True,
            'dates': dates,
            'messages': messages
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Lỗi: {str(e)}'}), 500

# API: Xóa entry (chỉ admin)
@app.route('/api/delete-entry', methods=['POST'])
def delete_entry():
    data = request.json
    password = data.get('password', '')
    entry_type = data.get('type', '')  # 'date' hoặc 'message'
    entry_id = data.get('id', '')
    
    if password != PASSWORD_TEST:
        return jsonify({'success': False, 'message': 'Không có quyền!'}), 401
    
    try:
        conn = get_db()
        c = conn.cursor()
        
        if entry_type == 'date':
            c.execute('DELETE FROM dates WHERE id = ?', (entry_id,))
        elif entry_type == 'message':
            c.execute('DELETE FROM messages WHERE id = ?', (entry_id,))
        else:
            return jsonify({'success': False, 'message': 'Loại không hợp lệ!'}), 400
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Đã xóa rồi!'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Lỗi: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
