from flask import Flask, render_template, request, redirect, session
import pyodbc

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for session management

def get_db_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=DESKTOP-9677S37;"
        "DATABASE=QLSVNhom;"
        "UID=sa;"
        "PWD=sql123"
    )

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        manv = request.form['manv']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("EXEC SP_LOGIN_NHANVIEN ?, ?", (manv, password))
        row = cursor.fetchone()
        conn.close()

        if row:
            status = row[0]
            manv_returned = row[1]

            if status == 'Đăng nhập thành công' and manv_returned:
                session['manv'] = manv_returned
                return redirect('/dashboard')
            else:
                return render_template('login.html', error='Đăng nhập thất bại!')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'manv' not in session:
        return redirect('/')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC SP_SEL_LOP_THEO_MANV ?", (session['manv'],))
    classes = cursor.fetchall()
    conn.close()
    return render_template('dashboard.html', manv=session['manv'], classes=classes)

@app.route('/students')
def students():
    if 'manv' not in session:
        return redirect('/')

    lop_id = request.args.get('lop_id')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC SP_SEL_SINHVIEN_THEO_LOP ?", (session['manv'],))
    students = cursor.fetchall()
    conn.close()
    return render_template('students.html', students=students, lop_id=lop_id)

@app.route('/update_student', methods=['GET', 'POST'])
def update_student():
    if 'manv' not in session:
        return redirect('/')
    
    sv_id = request.args.get('sv_id')
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        ten_moi = request.form['name']
        ngay_sinh_moi = request.form['dob']
        dia_chi_moi = request.form['address']
        cursor.execute("EXEC SP_UPDATE_SINHVIEN ?, ?, ?, ?, ?", (session['manv'], sv_id, ten_moi, ngay_sinh_moi, dia_chi_moi))
        conn.commit()
        conn.close()
        return redirect(f'/students?lop_id={request.form["lop_id"]}')
    
    cursor.execute("SELECT * FROM SINHVIEN WHERE MASV = ?", (sv_id,))
    student = cursor.fetchone()
    conn.close()
    return render_template('update_student.html', student=student)

@app.route('/add_score', methods=['GET', 'POST'])
def add_score():
    if 'manv' not in session:
        return redirect('/')
    
    sv_id = request.args.get('sv_id')
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        mahp = request.form['mahp']
        diem = request.form['score']
        cursor.execute("EXEC SP_INSERT_BANGDIEM ?, ?, ?, ?", (session['manv'], sv_id, mahp, diem))
        conn.commit()
        conn.close()
        return redirect(f'/students?lop_id={request.form["lop_id"]}')
    
    conn.close()
    return render_template('add_score.html', sv_id=sv_id)

@app.route('/view_scores')
def view_scores():
    if 'manv' not in session:
        return redirect('/')
    
    sv_id = request.args.get('sv_id')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC SP_XEM_BANGDIEM_THEO_SV ?, ?", (session['manv'], sv_id,))
    scores = cursor.fetchall()
    conn.close()
    return render_template('view_scores.html', sv_id=sv_id, scores=scores)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
