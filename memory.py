import sqlite3
import os

# مكان قاعدة البيانات
DB_PATH = "/home/abdullah/Desktop/KAI_ATLAS/chat_history.db"

def init_memory():
    """تجهيز جدول المحادثات"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_message(role, content):
    """حفظ رسالة جديدة"""
    init_memory()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO history (role, content) VALUES (?, ?)', (role, content))
    conn.commit()
    conn.close()

def get_recent_context(limit=5):
    """استرجاع آخر الرسائل للسياق"""
    init_memory()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT role, content FROM history ORDER BY id DESC LIMIT ?', (limit,))
    data = cursor.fetchall()
    conn.close()
    return data[::-1] # نعكس الترتيب عشان يبقى من القديم للجديد
