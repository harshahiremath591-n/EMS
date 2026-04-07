from flask import Flask, render_template, request, redirect, session, jsonify
import MySQLdb
import random
import os
from werkzeug.utils import secure_filename

# ✅ FIRST create app
app = Flask(__name__)
app.secret_key = "secret123"

# ✅ THEN configure
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your_app_password'

# (optional mail)
from flask_mail import Mail
mail = Mail(app)

db = MySQLdb.connect(
    host="localhost",
    user="root",
    password="Harsha@123",
    database="electrician_db"
)
cursor = db.cursor()

# ---------- LOGIN ----------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",(u,p))
        user = cursor.fetchone()

        if user:
           session['user'] = user[1]
           session['role'] = user[3]
            return redirect('/')
        else:
            return "Invalid Login ❌"

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- DASHBOARD ----------
@app.route('/')
def dashboard():
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM electricians")
    e = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs")
    j = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks")
    t = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM materials")
    m = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 5")
    recent_jobs = cursor.fetchall()

    return render_template(
        'dashboard.html',
        e=e,
        j=j,
        t=t,
        m=m,
        recent_jobs=recent_jobs
    )


# ---------- ELECTRICIANS ----------
@app.route('/electricians')
def electricians():
    if 'user' not in session:
        return redirect('/login')

    search = request.args.get('search')

    if search:
        cursor.execute("""
        SELECT * FROM electricians
        WHERE name LIKE %s OR skill LIKE %s
        """, ('%' + search + '%', '%' + search + '%'))
    else:
        cursor.execute("SELECT * FROM electricians")

    data = cursor.fetchall()
    return render_template('electricians.html', data=data)


@app.route('/add_electrician', methods=['POST'])
def add_electrician():
    cursor.execute("INSERT INTO electricians(name,phone,skill) VALUES(%s,%s,%s)",
                   (request.form['name'],request.form['phone'],request.form['skill']))
    db.commit()
    return redirect('/electricians')


@app.route('/delete_electrician/<int:id>')
def delete_electrician(id):
    cursor.execute("DELETE FROM electricians WHERE id=%s",(id,))
    db.commit()
    return redirect('/electricians')


@app.route('/edit_electrician/<int:id>', methods=['GET','POST'])
def edit_electrician(id):
    if request.method == 'POST':
        cursor.execute("UPDATE electricians SET name=%s, phone=%s, skill=%s WHERE id=%s",
                       (request.form['name'],request.form['phone'],request.form['skill'],id))
        db.commit()
        return redirect('/electricians')

    cursor.execute("SELECT * FROM electricians WHERE id=%s",(id,))
    e = cursor.fetchone()
    return render_template('edit_electrician.html', e=e)


# ---------- JOBS ----------
@app.route('/jobs')
def jobs():
    cursor = db.cursor()

    # Fetch jobs
    cursor.execute("SELECT * FROM jobs")
    jobs_data = cursor.fetchall()

    # Dashboard counts (VERY IMPORTANT)
    cursor.execute("SELECT COUNT(*) FROM electricians")
    e = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs")
    j = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks")
    t = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM materials")
    m = cursor.fetchone()[0]

    # Recent jobs
    cursor.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 5")
    recent_jobs = cursor.fetchall()

    return render_template(
        'jobs.html',
        jobs=jobs_data,
        e=e,
        j=j,
        t=t,
        m=m,
        recent_jobs=recent_jobs
    )

# ---------- TASKS ----------
@app.route('/tasks')
def tasks():
    if 'user' not in session:
        return redirect('/login')

    cursor.execute("""
    SELECT tasks.id, jobs.title, electricians.name, tasks.status
    FROM tasks
    LEFT JOIN jobs ON tasks.job_id = jobs.id
    LEFT JOIN electricians ON tasks.electrician_id = electricians.id
    """)
    data = cursor.fetchall()

    cursor.execute("SELECT * FROM jobs")
    jobs = cursor.fetchall()

    cursor.execute("SELECT * FROM electricians")
    electricians = cursor.fetchall()

    return render_template('tasks.html', data=data, jobs=jobs, electricians=electricians)


# ---------- MATERIALS ----------
@app.route('/materials')
def materials():
    if 'user' not in session:
        return redirect('/login')

    cursor.execute("SELECT * FROM materials")
    data = cursor.fetchall()

    return render_template('materials.html', data=data)

    #--------OTP GENERATION AND EMAIL SENDING--------
@app.route('/send_otp', methods=['POST'])
def send_otp():
    email = request.form['email']

    otp = str(random.randint(1000,9999))
    session['otp'] = otp
    session['email'] = email

    msg = Message('Your OTP Code',
                  sender='your_email@gmail.com',
                  recipients=[email])
    msg.body = f'Your OTP is {otp}'

    mail.send(msg)

    return render_template('verify_otp.html')


@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    user_otp = request.form['otp']

    if user_otp == session.get('otp'):
        session['user'] = session['email']
        return redirect('/')
    else:
        return "Invalid OTP ❌"
    
    #---------admin--------
@app.route('/admin')
def admin():
    # Check login
    if 'user' not in session:
        return redirect('/login')

    # Check admin role
    if session.get('role') != 'admin':
        return "Access Denied ❌"

    cursor = db.cursor()

    # Dashboard counts
    cursor.execute("SELECT COUNT(*) FROM electricians")
    e = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs")
    j = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks")
    t = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM materials")
    m = cursor.fetchone()[0]
    print("ROLE:", session.get('role'))

    return render_template('admin.html', e=e, j=j, t=t, m=m)

    #--------users--------
@app.route('/users')
def users():
    if 'user' not in session or session.get('role') != 'admin':
        return redirect('/login')

    cursor = db.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    return render_template('users.html', users=users)
 #------delete user--------
@app.route('/delete_user/<int:id>')
def delete_user(id):
    cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (id,))
    db.commit()
    return redirect('/users')

#-------notifications--------
@app.route('/notifications')
def notifications():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM notifications ORDER BY id DESC LIMIT 5")
    data = cursor.fetchall()
    return {'notifications': data}


        #--------Uploade file--------
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']

    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        return f"Uploaded: {filename}"
    
# ---------- RUN ----------
import os

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))