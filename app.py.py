from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"

# --- قاعدة البيانات ---
def init_db():
    if not os.path.exists("database.db"):
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, password TEXT, role TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS students
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, attendance INTEGER DEFAULT 0, grades INTEGER DEFAULT 0)''')
        c.execute('''CREATE TABLE IF NOT EXISTS content
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, type TEXT, link TEXT, teacher TEXT)''')
        conn.commit()
        conn.close()

init_db()

# --- الصفحة الرئيسية ---
@app.route('/')
def index():
    return render_template('login.html')

# --- تسجيل الدخول ---
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
    user = c.fetchone()
    conn.close()
    if user:
        role = user[3]
        return redirect(url_for('dashboard', role=role, username=username))
    else:
        flash("خطأ في اسم المستخدم أو كلمة المرور")
        return redirect(url_for('index'))

# --- لوحة التحكم ---
@app.route('/dashboard/<role>/<username>')
def dashboard(role, username):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM students")
    students = c.fetchall()
    c.execute("SELECT * FROM content")
    contents = c.fetchall()
    c.execute("SELECT * FROM users WHERE role='teacher'")
    teachers = c.fetchall()
    conn.close()
    if role == "admin":
        return render_template('dashboard_admin.html', username=username, students=students, contents=contents, teachers=teachers)
    elif role == "teacher":
        return render_template('dashboard_teacher.html', username=username, contents=contents, students=students)
    elif role == "student":
        return render_template('dashboard_student.html', username=username, contents=contents, students=students)
    else:
        flash("دور غير معروف")
        return redirect(url_for('index'))

# --- إضافة محتوى ---
@app.route('/add_content', methods=['POST'])
def add_content():
    title = request.form['title']
    type_ = request.form['type']
    link = request.form['link']
    teacher = request.form.get('teacher','')
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO content (title,type,link,teacher) VALUES (?,?,?,?)",(title,type_,link,teacher))
    conn.commit()
    conn.close()
    flash("تم إضافة المحتوى")
    return redirect(request.referrer)

# --- إضافة طالب ---
@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.form['name']
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO students (name) VALUES (?)",(name,))
    conn.commit()
    conn.close()
    flash("تم إضافة الطالب")
    return redirect(request.referrer)

# --- إضافة مدرس ---
@app.route('/add_teacher', methods=['POST'])
def add_teacher():
    username = request.form['username']
    password = request.form['password']
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",(username,password,'teacher'))
    conn.commit()
    conn.close()
    flash("تم إضافة المدرس")
    return redirect(request.referrer)

# --- تسجيل حضور ---
@app.route('/mark_attendance/<int:student_id>', methods=['POST'])
def mark_attendance(student_id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("UPDATE students SET attendance = attendance + 1 WHERE id=?",(student_id,))
    conn.commit()
    conn.close()
    flash("تم تسجيل الحضور")
    return redirect(request.referrer)

# --- تحديث درجات ---
@app.route('/update_grade/<int:student_id>', methods=['POST'])
def update_grade(student_id):
    grade = int(request.form['grade'])
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("UPDATE students SET grades=? WHERE id=?",(grade,student_id))
    conn.commit()
    conn.close()
    flash("تم تحديث الدرجة")
    return redirect(request.referrer)

if __name__ == '__main__':
    app.run(debug=True)