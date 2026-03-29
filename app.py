from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import random
import string
import time
app = Flask(__name__)
app.secret_key = 'supersecretkey'

DB = 'database.db'

# ============ DATABASE INIT ============
# ============ DATABASE INIT ============
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fname TEXT,
                    lname TEXT,
                    email TEXT UNIQUE,
                    phone TEXT,
                    password TEXT,
                    dept TEXT,
                    otp_verified INTEGER DEFAULT 0
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    topic TEXT,
                    score INTEGER,
                    total INTEGER,
                    time_taken INTEGER
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    rating INTEGER,
                    comment TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
    conn.commit()
    conn.close()

init_db()  # keep this line so DB initializes when the app starts

# ============ TOPICS DATA ============
all_topics = {
    "CSE":[
        {"topic":"Programming Basics","level":"Easy","video":"https://www.youtube.com/embed/kqtD5dpn9C8","notes":"Intro to programming","application":"Software apps","project":"Calculator","tools":"Python"},
        {"topic":"Data Structures","level":"Medium","video":"https://www.youtube.com/embed/bum_19loj9A","notes":"DS Notes","application":"Efficient storage","project":"Linked List App","tools":"Python"},
        {"topic":"DBMS","level":"Medium","video":"https://www.youtube.com/embed/ztHopE5Wnpc","notes":"DB Notes","application":"Data management","project":"Student DB","tools":"MySQL"},
        {"topic":"Operating Systems","level":"Medium","video":"https://www.youtube.com/embed/26QPDBe-NB8","notes":"OS Notes","application":"Task scheduling","project":"OS Scheduler","tools":"Linux"},
        {"topic":"Computer Networks","level":"Medium","video":"https://www.youtube.com/embed/qiQR5rTSshw","notes":"Network Notes","application":"Communication","project":"LAN Setup","tools":"Packet Tracer"},
        {"topic":"Machine Learning","level":"Hard","video":"https://www.youtube.com/embed/GwIo3gDZCVQ","notes":"ML Notes","application":"AI apps","project":"ML Predictor","tools":"Python"},
        {"topic":"Algorithms","level":"Hard","video":"https://www.youtube.com/embed/8hly31xKli0","notes":"Algo Notes","application":"Optimization","project":"Sorting Visualizer","tools":"Python"},
        {"topic":"Python","level":"Easy","video":"https://www.youtube.com/embed/_uQrJ0TkZlc","notes":"Python Basics","application":"Scripting","project":"Python Quiz App","tools":"Python"},
        {"topic":"Java","level":"Medium","video":"https://www.youtube.com/embed/grEKMHGYyns","notes":"Java Notes","application":"Enterprise apps","project":"Java Bank App","tools":"Java"},
        {"topic":"Web Development","level":"Easy","video":"https://www.youtube.com/embed/UB1O30fR-EE","notes":"HTML,CSS,JS Notes","application":"Web apps","project":"Portfolio Site","tools":"VSCode"},
    ],
    "ECE":[
        {"topic":"Digital Electronics","level":"Easy","video":"https://www.youtube.com/embed/7tY6HDyP6sA","notes":"Logic gates, Flip-flops","application":"Circuits","project":"Traffic Light Controller","tools":"Multisim"},
        {"topic":"Microprocessors","level":"Medium","video":"https://www.youtube.com/embed/OH9Tt4RZtUs","notes":"8085 basics","application":"Embedded systems","project":"Simple ALU","tools":"Proteus"},
        {"topic":"Analog Circuits","level":"Medium","video":"https://www.youtube.com/embed/TLjA0FhxeJ0","notes":"Op-amp, Filters","application":"Signal processing","project":"Amplifier","tools":"LTSpice"},
        {"topic":"Communication Systems","level":"Medium","video":"https://www.youtube.com/embed/U3kA-3jYb2c","notes":"AM, FM","application":"Wireless communication","project":"FM Transmitter","tools":"MATLAB"},
        {"topic":"Signals & Systems","level":"Medium","video":"https://www.youtube.com/embed/mTjRsh3l-Vo","notes":"Fourier, Laplace","application":"Signal Analysis","project":"Filter Design","tools":"MATLAB"},
        {"topic":"VLSI","level":"Hard","video":"https://www.youtube.com/embed/qyK1nFqX7iI","notes":"Chip Design","application":"Hardware","project":"Adder Circuit","tools":"Cadence"},
        {"topic":"Control Systems","level":"Medium","video":"https://www.youtube.com/embed/_kWg2fF2N2c","notes":"PID Controllers","application":"Automation","project":"Temperature Controller","tools":"MATLAB"},
        {"topic":"Embedded Systems","level":"Hard","video":"https://www.youtube.com/embed/TZc-gk0mFh0","notes":"MCU Programming","application":"IoT Devices","project":"Smart Home","tools":"Arduino"},
        {"topic":"Power Electronics","level":"Medium","video":"https://www.youtube.com/embed/lGn8uHJ0Kvk","notes":"Converters, Inverters","application":"Industrial","project":"DC-DC Converter","tools":"MATLAB"},
        {"topic":"Digital Signal Processing","level":"Hard","video":"https://www.youtube.com/embed/He9PLoZyX2k","notes":"FFT, Filters","application":"Audio/Video","project":"Audio Equalizer","tools":"MATLAB"},
    ],
    "IT":[
        {"topic":"Networking Basics","level":"Easy","video":"https://www.youtube.com/embed/qiQR5rTSshw","notes":"IP, LAN, WAN","application":"Internet setup","project":"LAN Design","tools":"Packet Tracer"},
        {"topic":"Cybersecurity","level":"Medium","video":"https://www.youtube.com/embed/YxnF8v-5Bq0","notes":"Firewalls, Encryption","application":"Data protection","project":"Password Manager","tools":"Python"},
        {"topic":"Cloud Computing","level":"Medium","video":"https://www.youtube.com/embed/BaPFIDB16vA","notes":"AWS, Azure","application":"Cloud apps","project":"Cloud Storage","tools":"AWS"},
        {"topic":"Data Analytics","level":"Medium","video":"https://www.youtube.com/embed/ua-CiDNNj30","notes":"Data Mining","application":"Insights","project":"Sales Analysis","tools":"Python"},
        {"topic":"Web Development","level":"Easy","video":"https://www.youtube.com/embed/UB1O30fR-EE","notes":"HTML,CSS,JS","application":"Web apps","project":"Portfolio","tools":"VSCode"},
        {"topic":"Database","level":"Medium","video":"https://www.youtube.com/embed/ztHopE5Wnpc","notes":"SQL, NoSQL","application":"Data management","project":"Student DB","tools":"MySQL"},
        {"topic":"Python Programming","level":"Easy","video":"https://www.youtube.com/embed/_uQrJ0TkZlc","notes":"Python Basics","application":"Scripting","project":"Quiz App","tools":"Python"},
        {"topic":"Java Programming","level":"Medium","video":"https://www.youtube.com/embed/grEKMHGYyns","notes":"Java Basics","application":"Enterprise apps","project":"Bank App","tools":"Java"},
        {"topic":"Machine Learning","level":"Hard","video":"https://www.youtube.com/embed/GwIo3gDZCVQ","notes":"ML Basics","application":"AI apps","project":"Predictor","tools":"Python"},
        {"topic":"Networking Security","level":"Hard","video":"https://www.youtube.com/embed/6K1zVjvTqak","notes":"SSL, VPN","application":"Secure networks","project":"Firewall Config","tools":"Python"},
    ],
    "EEE":[
        {"topic":"Circuit Theory","level":"Easy","video":"https://www.youtube.com/embed/7tY6HDyP6sA","notes":"Voltage, Current","application":"Basic circuits","project":"Voltage Divider","tools":"Multisim"},
        {"topic":"Electrical Machines","level":"Medium","video":"https://www.youtube.com/embed/TyqvMvh7U8A","notes":"Motors, Generators","application":"Power systems","project":"DC Motor Control","tools":"MATLAB"},
        {"topic":"Power Systems","level":"Medium","video":"https://www.youtube.com/embed/syGy9ABkK88","notes":"Transmission","application":"Grid","project":"Load Flow","tools":"MATLAB"},
        {"topic":"Power Electronics","level":"Medium","video":"https://www.youtube.com/embed/lGn8uHJ0Kvk","notes":"Converters, Inverters","application":"Industrial","project":"DC-DC Converter","tools":"MATLAB"},
        {"topic":"Control Systems","level":"Medium","video":"https://www.youtube.com/embed/_kWg2fF2N2c","notes":"PID","application":"Automation","project":"Temperature Control","tools":"MATLAB"},
        {"topic":"Electrical Measurements","level":"Easy","video":"https://www.youtube.com/embed/kxvTQ3vssyY","notes":"Meters, Instruments","application":"Lab","project":"Measurement Kit","tools":"Multimeter"},
        {"topic":"Renewable Energy","level":"Medium","video":"https://www.youtube.com/embed/1Grz2L9H1Xk","notes":"Solar, Wind","application":"Green tech","project":"Solar Tracker","tools":"Arduino"},
        {"topic":"Microcontrollers","level":"Hard","video":"https://www.youtube.com/embed/TZc-gk0mFh0","notes":"Embedded","application":"IoT","project":"Smart Home","tools":"Arduino"},
        {"topic":"High Voltage Engineering","level":"Hard","video":"https://www.youtube.com/embed/2ZrIBG5E8ws","notes":"Insulation, Testing","application":"Power Safety","project":"Insulation Tester","tools":"Lab"},
        {"topic":"Electrical Drives","level":"Medium","video":"https://www.youtube.com/embed/6K1zVjvTqak","notes":"Motor drives","application":"Industrial","project":"Conveyor Drive","tools":"MATLAB"},
    ],
    "MECH":[
        {"topic":"Thermodynamics","level":"Medium","video":"https://www.youtube.com/embed/8NsI0D1zQJc","notes":"Heat, Work","application":"Engines","project":"Steam Engine Model","tools":"MATLAB"},
        {"topic":"Fluid Mechanics","level":"Medium","video":"https://www.youtube.com/embed/1p0CZpWeo3U","notes":"Fluid flow","application":"Pipes, Pumps","project":"Water Pump","tools":"MATLAB"},
        {"topic":"Strength of Materials","level":"Medium","video":"https://www.youtube.com/embed/DmEoPkyg1Qw","notes":"Stress, Strain","application":"Structural","project":"Beam Design","tools":"AutoCAD"},
        {"topic":"Mechanics of Machines","level":"Medium","video":"https://www.youtube.com/embed/7JMz5aPp5f0","notes":"Gears, Linkages","application":"Machines","project":"Gearbox","tools":"SolidWorks"},
        {"topic":"CAD/CAM","level":"Easy","video":"https://www.youtube.com/embed/UB1O30fR-EE","notes":"Design software","application":"Models","project":"3D Model","tools":"AutoCAD"},
        {"topic":"Heat Transfer","level":"Medium","video":"https://www.youtube.com/embed/0k3cR_Z5P-A","notes":"Conduction, Convection","application":"Cooling","project":"Heat Exchanger","tools":"MATLAB"},
        {"topic":"Manufacturing Technology","level":"Medium","video":"https://www.youtube.com/embed/1Gk6HUbN3Kk","notes":"Processes","application":"Production","project":"Lathe Project","tools":"Workshop"},
        {"topic":"Robotics","level":"Hard","video":"https://www.youtube.com/embed/TZc-gk0mFh0","notes":"Automation","application":"Industry","project":"Pick & Place Robot","tools":"Arduino"},
        {"topic":"Automobile Engineering","level":"Medium","video":"https://www.youtube.com/embed/3oWUzQX9nTg","notes":"Vehicle systems","application":"Cars","project":"Engine Assembly","tools":"MATLAB"},
        {"topic":"Mechatronics","level":"Hard","video":"https://www.youtube.com/embed/GwIo3gDZCVQ","notes":"Electro-Mechanical","application":"Smart devices","project":"Line Follower","tools":"Arduino"},
    ]
}
DEPT_QUIZ = {
    "CSE": [
        {"question": "What is {{ topic }} mainly about?", "options": ["Algorithms", "Circuits", "Machines", "Structures"], "answer": "Algorithms"},
        {"question": "Which language is commonly used in {{ topic }}?", "options": ["Python", "VHDL", "MATLAB", "CIVIL"], "answer": "Python"},
        {"question": "Which data structure is important in {{ topic }}?", "options": ["Linked List", "Resistor", "Torque", "Beam"], "answer": "Linked List"},
        {"question": "Which programming paradigm is used in {{ topic }}?", "options": ["Object-Oriented", "Functional", "Procedural", "All of the above"], "answer": "All of the above"},
        {"question": "Which database is used in {{ topic }}?", "options": ["MySQL", "Multisim", "STAAD", "AutoCAD"], "answer": "MySQL"},
        {"question": "Which tool is used for version control in {{ topic }}?", "options": ["Git", "ANSYS", "SolidWorks", "MATLAB"], "answer": "Git"},
        {"question": "Which is a network concept in {{ topic }}?", "options": ["TCP/IP", "Load", "Stress", "Kinetic Energy"], "answer": "TCP/IP"},
        {"question": "Which frontend technology is used in {{ topic }}?", "options": ["HTML", "Arduino", "AutoCAD", "STAAD"], "answer": "HTML"},
        {"question": "Which language is used for AI in {{ topic }}?", "options": ["Python", "C++", "Java", "MATLAB"], "answer": "Python"},
        {"question": "Which software is used for simulation in {{ topic }}?", "options": ["MATLAB", "Multisim", "ANSYS", "SolidWorks"], "answer": "MATLAB"},
    ],

    "ECE": [
        {"question": "What is {{ topic }} mainly about?", "options": ["Electronics", "Algorithms", "Structures", "Machines"], "answer": "Electronics"},
        {"question": "Which is a core component in {{ topic }}?", "options": ["Transistor", "Linked List", "Torque", "Beam"], "answer": "Transistor"},
        {"question": "Which tool is used in {{ topic }}?", "options": ["Multisim", "MATLAB", "Git", "STAAD"], "answer": "Multisim"},
        {"question": "Which signal type is used in {{ topic }}?", "options": ["Analog", "Digital", "Both", "None"], "answer": "Both"},
        {"question": "Which modulation technique is used in {{ topic }}?", "options": ["AM/FM", "PWM", "Both", "None"], "answer": "Both"},
        {"question": "Which embedded device is used in {{ topic }}?", "options": ["Arduino", "Python", "C++", "MATLAB"], "answer": "Arduino"},
        {"question": "Which protocol is used in {{ topic }}?", "options": ["UART", "SPI", "I2C", "All of the above"], "answer": "All of the above"},
        {"question": "Which software is used for simulation in {{ topic }}?", "options": ["MATLAB", "Multisim", "ANSYS", "SolidWorks"], "answer": "MATLAB"},
        {"question": "Which energy concept is studied in {{ topic }}?", "options": ["Signal Power", "Kinetic Energy", "Voltage", "Torque"], "answer": "Signal Power"},
        {"question": "Which software is used for PCB design in {{ topic }}?", "options": ["KiCad", "VS Code", "MATLAB", "SolidWorks"], "answer": "KiCad"},
    ],

    "EEE": [
        {"question": "What is {{ topic }} mainly about?", "options": ["Electrical Circuits", "Machines", "Structures", "Algorithms"], "answer": "Electrical Circuits"},
        {"question": "Which component is core in {{ topic }}?", "options": ["Resistor", "Transistor", "Gear", "Beam"], "answer": "Resistor"},
        {"question": "Which energy type is considered in {{ topic }}?", "options": ["Electrical", "Kinetic", "Potential", "Chemical"], "answer": "Electrical"},
        {"question": "Which law is important in {{ topic }}?", "options": ["Ohm's Law", "Newton's Law", "Hooke's Law", "Pascal's Law"], "answer": "Ohm's Law"},
        {"question": "Which tool/software is used in {{ topic }}?", "options": ["MATLAB", "Multisim", "ANSYS", "SolidWorks"], "answer": "Multisim"},
        {"question": "Which measurement unit is used in {{ topic }}?", "options": ["Volt", "Pascal", "Torque", "Byte"], "answer": "Volt"},
        {"question": "Which machine is studied in {{ topic }}?", "options": ["Transformer", "Engine", "CPU", "Concrete Mixer"], "answer": "Transformer"},
        {"question": "Which concept is related to power in {{ topic }}?", "options": ["Active/Reactive Power", "Load", "Stress", "Torque"], "answer": "Active/Reactive Power"},
        {"question": "Which type of circuit is studied in {{ topic }}?", "options": ["AC/DC", "Analog", "Digital", "All"], "answer": "All"},
        {"question": "Which software is used for design in {{ topic }}?", "options": ["MATLAB", "SolidWorks", "AutoCAD", "STAAD"], "answer": "MATLAB"},
    ],

    "IT": [
        {"question": "What is {{ topic }} mainly about?", "options": ["Information Technology", "Electronics", "Machines", "Civil Structures"], "answer": "Information Technology"},
        {"question": "Which language is used in {{ topic }}?", "options": ["Python", "CIVIL", "VHDL", "MATLAB"], "answer": "Python"},
        {"question": "Which database is important in {{ topic }}?", "options": ["MySQL", "ANSYS", "STAAD", "SolidWorks"], "answer": "MySQL"},
        {"question": "Which concept is key in {{ topic }}?", "options": ["Networking", "Torque", "Stress", "Beam"], "answer": "Networking"},
        {"question": "Which frontend technology is used in {{ topic }}?", "options": ["HTML/CSS", "SolidWorks", "AutoCAD", "Multisim"], "answer": "HTML/CSS"},
        {"question": "Which software is used for simulation in {{ topic }}?", "options": ["MATLAB", "Git", "ANSYS", "STAAD"], "answer": "MATLAB"},
        {"question": "Which programming paradigm is used in {{ topic }}?", "options": ["Object-Oriented", "Procedural", "Functional", "All"], "answer": "All"},
        {"question": "Which tool is used for version control in {{ topic }}?", "options": ["Git", "ANSYS", "MATLAB", "SolidWorks"], "answer": "Git"},
        {"question": "Which network concept is studied in {{ topic }}?", "options": ["TCP/IP", "Voltage", "Beam", "Stress"], "answer": "TCP/IP"},
        {"question": "Which software is used for AI in {{ topic }}?", "options": ["Python", "MATLAB", "C++", "Java"], "answer": "Python"},
    ],

    "MECH": [
        {"question": "What is {{ topic }} mainly about?", "options": ["Machines", "Structures", "Electronics", "Algorithms"], "answer": "Machines"},
        {"question": "Which software/tool is used in {{ topic }}?", "options": ["SolidWorks", "MATLAB", "Multisim", "STAAD"], "answer": "SolidWorks"},
        {"question": "Which law is studied in {{ topic }}?", "options": ["Newton's Law", "Ohm's Law", "Hooke's Law", "Pascal's Law"], "answer": "Newton's Law"},
        {"question": "Which energy is considered in {{ topic }}?", "options": ["Kinetic Energy", "Potential Energy", "Electrical Energy", "Signal Power"], "answer": "Kinetic Energy"},
        {"question": "Which material is studied in {{ topic }}?", "options": ["Steel", "Copper", "Concrete", "Plastic"], "answer": "Steel"},
        {"question": "Which mechanism is studied in {{ topic }}?", "options": ["Gear", "Beam", "CPU", "Transistor"], "answer": "Gear"},
        {"question": "Which measurement unit is used in {{ topic }}?", "options": ["Torque", "Volt", "Pascal", "Newton"], "answer": "Torque"},
        {"question": "Which machine is commonly analyzed in {{ topic }}?", "options": ["Engine", "CPU", "Arduino", "Concrete Mixer"], "answer": "Engine"},
        {"question": "Which test is done in {{ topic }}?", "options": ["Stress Test", "Simulation Test", "Voltage Test", "Concrete Mix Test"], "answer": "Stress Test"},
        {"question": "Which software is used for simulation in {{ topic }}?", "options": ["ANSYS", "MATLAB", "Multisim", "SolidWorks"], "answer": "ANSYS"},
    ],
}

# ============ HELPERS ============
def get_db_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

# ============ ROUTES ============

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        fname = request.form['fname']
        lname = request.form['lname']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        otp = generate_otp()
        session['otp'] = otp
        # Remove 'dept' here
        session['temp_user'] = {
            'fname': fname,
            'lname': lname,
            'email': email,
            'phone': phone,
            'password': password
        }

        flash(f"Your OTP is {otp} (normally sent via SMS/email)")
        return redirect(url_for('otp_verify'))
    return render_template("register.html")

# OTP VERIFY
@app.route("/otp_verify", methods=["GET","POST"])
def otp_verify():
    if request.method == "POST":
        user_otp = request.form['otp']
        if user_otp == session.get('otp'):
            user = session.get('temp_user')
            conn = get_db_connection()
            try:
                conn.execute(
                    "INSERT INTO users (fname, lname, email, phone, password, otp_verified) VALUES (?,?,?,?,?,1)",
                    (user['fname'], user['lname'], user['email'], user['phone'], user['password'])
                )
                conn.commit()
            except:
                flash("Email already registered")
                return redirect(url_for('login'))
            conn.close()
            session.pop('otp')
            session.pop('temp_user')
            flash("Registration successful! Please login.")
            return redirect(url_for('login'))
        else:
            flash("Invalid OTP")
    return render_template("otp_verify.html")

# LOGIN
@app.route("/", methods=["GET","POST"])
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form['email']
        password=request.form['password']
        conn=get_db_connection()
        user=conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email,password)).fetchone()
        conn.close()
        if user:
            session['user_id']=user['id']
            session['user_name']=user['fname']
            session['user_dept']=user['dept']
            flash("Login successful")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials")
    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html", user=session['user_name'], departments=all_topics.keys())

# TOPICS
@app.route("/topics/<dept>")
def topics(dept):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template("topics.html", dept=dept, topics=all_topics.get(dept, []))

# LEARN
@app.route("/learn/<dept>/<topic>")
def learn(dept, topic):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    topic_name = topic.replace('_', ' ')
    
    topic_data = next((t for t in all_topics.get(dept, []) if t["topic"] == topic_name), None)
    if not topic_data:
        flash("Topic not found!")
        return redirect(url_for('topics', dept=dept))
    
    return render_template("learn.html", topic=topic_name, data=topic_data, dept=dept)

# TEST
@app.route("/test/<dept>/<topic>", methods=["GET", "POST"])
def test(dept, topic):
    quiz_template = DEPT_QUIZ.get(dept.upper(), DEPT_QUIZ["CSE"])  # fallback to CSE if dept not found
    
    # Replace {{ topic }} dynamically in questions using f-string
    quiz = []
    for q in quiz_template:
        quiz.append({
            "question": q["question"].replace("{{ topic }}", topic.replace("_", " ")),
            "options": q["options"],
            "answer": q["answer"]
        })
    
    # Store quiz in session so submit_test can access it
    session[f'quiz_{topic.replace(" ", "_")}'] = quiz
    session['start_time'] = time.time()
    
    # Enumerate for Jinja
    quiz_enumerated = list(enumerate(quiz))
    
    return render_template("test.html", topic=topic.replace("_", " "), quiz=quiz_enumerated, start_time=session['start_time'])
# LOGOUT
@app.route('/submit_test/<topic>', methods=['POST'])
def submit_test(topic):
    topic_key = topic.replace(" ", "_")  # same as in session
    
    start_time = session.get('start_time', time.time())
    time_taken = round(time.time() - start_time, 2)

    quiz = session.get(f'quiz_{topic_key}', [])
    
    score = 0
    for i, q in enumerate(quiz):
        selected = request.form.get(f'q{i}')
        if selected == q['answer']:
            score += 1

    total = len(quiz)

    # clear quiz and start_time from session
    session.pop(f'quiz_{topic_key}', None)
    session.pop('start_time', None)

    return render_template('results.html', score=score, total=total, time_taken=time_taken)
@app.route("/before_test/<dept>/<topic>")
def before_test(dept, topic):
    quiz_template = DEPT_QUIZ.get(dept.upper(), DEPT_QUIZ["CSE"])
    total_questions = len(quiz_template)
    return render_template("before_test.html", topic=topic.replace("_", " "), dept=dept, total_questions=total_questions)

from flask import Flask, render_template, request, redirect, url_for



# Example route to show results

# Route to handle feedback submission
@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session:
        flash("Please login first to submit feedback")
        return redirect(url_for('login'))

    user_id = session['user_id']
    rating = request.form.get('rating')
    comment = request.form.get('feedback')

    if not rating:
        flash("Please provide a rating")
        return redirect(request.referrer)  # stay on the results page

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO feedback (user_id, rating, comment) VALUES (?, ?, ?)",
        (user_id, rating, comment)
    )
    conn.commit()
    conn.close()

    flash("Thank you for your feedback!")
    return redirect(url_for('dashboard'))


    
    conn = get_db_connection()
    score_data = conn.execute(
        "SELECT * FROM scores WHERE user_id=? AND topic=?", 
        (user_id, topic.replace("_"," "))
    ).fetchone()
    conn.close()

    if not score_data:
        flash("You haven't taken this test yet!")
        return redirect(url_for('learn', dept=session.get('user_dept'), topic=topic))

    return render_template("results.html", score=score_data["score"], total=score_data["total"], time_taken=score_data["time_taken"])
@app.route("/logout")
def logout():
    session.clear()  # this clears user session data
    # Clear any remaining flashes
    # Flash messages are stored in session['_flashes']
    session.pop('_flashes', None)
    flash("Logged out successfully")
    return redirect(url_for('login'))

# RUN
if __name__=="__main__":
    app.run()