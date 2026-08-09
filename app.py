from flask import Flask, render_template, request, redirect, url_for, Response, json, flash
import cv2
import csv
import os
import numpy as np
from PIL import Image
from datetime import datetime

app = Flask(__name__)
app.secret_key = "super_secret_attendance_system_key"

# Constants & Paths
CSV_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.csv"
DATASET_PATH = "dataset"
TRAINER_DIR = "trainer"
TRAINER_PATH = os.path.join(TRAINER_DIR, "trainer.yml")
CASCADE_PATH = "haarcascade_frontalface_default.xml"
CONFIG_JSON = "timetable_config.json"

DEFAULT_CONFIG = {
    "timetable": [
        {"slot": "09:00 - 11:00", "days": {"Monday": "—", "Tuesday": "—", "Wednesday": "—", "Thursday": "—", "Friday": "Formal Methods II", "Saturday": "—"}},
        {"slot": "11:00 - 01:00", "days": {"Monday": "—", "Tuesday": "Formal Methods II", "Wednesday": "Formal Methods II / Systems - IV", "Thursday": "—", "Friday": "—", "Saturday": "—"}},
        {"slot": "01:00 - 02:00", "days": {"Monday": "Lunch Break", "Tuesday": "Lunch Break", "Wednesday": "Lunch Break", "Thursday": "Lunch Break", "Friday": "Lunch Break", "Saturday": "Lunch Break"}},
        {"slot": "02:00 - 04:00", "days": {"Monday": "—", "Tuesday": "—", "Wednesday": "—", "Thursday": "—", "Friday": "—", "Saturday": "—"}},
        {"slot": "04:00 - 06:00", "days": {"Monday": "Systems - IV", "Tuesday": "—", "Wednesday": "Software Comprehension", "Thursday": "Software Comprehension", "Friday": "—", "Saturday": "—"}}
    ],
    "passkeys": {
        "Formal Methods II": "fm2026",
        "Software Comprehension": "sc2026",
        "Systems - IV": "sys4pass",
        "Formal Methods II / Systems - IV": "sysfm"
    }
}

if os.path.exists(CONFIG_JSON):
    try:
        with open(CONFIG_JSON, "r") as f:
            test_data = json.load(f)
            if isinstance(test_data.get("timetable"), dict):
                os.remove(CONFIG_JSON)
    except:
        os.remove(CONFIG_JSON)

def load_config():
    if os.path.exists(CONFIG_JSON):
        with open(CONFIG_JSON, "r") as f:
            return json.load(f)
    else:
        with open(CONFIG_JSON, "w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        return DEFAULT_CONFIG

def save_config(data):
    with open(CONFIG_JSON, "w") as f:
        json.dump(data, f, indent=4)

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f: csv.writer(f).writerow(["ID", "Name"])
if not os.path.exists(ATTENDANCE_FILE):
    with open(ATTENDANCE_FILE, "w", newline="") as f: csv.writer(f).writerow(["ID", "Name", "Subject", "Date", "Time"])
if not os.path.exists(DATASET_PATH): os.makedirs(DATASET_PATH)

current_subject = None
marked_students = set()

def load_students():
    students = {}
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row: students[int(row[0])] = row[1]
    return students

def gen_attendance_frames():
    global current_subject, marked_students
    detector = cv2.CascadeClassifier(CASCADE_PATH)
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    if not os.path.exists(TRAINER_PATH): return
    recognizer.read(TRAINER_PATH)
    students = load_students()
    cam = cv2.VideoCapture(0)
    while True:
        ret, img = cam.read()
        if not ret: break
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = detector.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            id, conf = recognizer.predict(face)
            if conf < 90:
                name = students.get(id, "Unknown")
                if id not in marked_students and name != "Unknown":
                    now = datetime.now()
                    with open(ATTENDANCE_FILE, "a", newline="") as f:
                        csv.writer(f).writerow([id, name, current_subject, now.strftime("%d-%m-%Y"), now.strftime("%H:%M:%S")])
                    marked_students.add(id)
            else: name = "Unknown"
            cv2.putText(img, f"{name} ({round(100 - conf)}%)", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
        ret, buffer = cv2.imencode('.jpg', img)
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    cam.release()

@app.route('/')
def index():
    config = load_config()
    return render_template('index.html', timetable=config['timetable'], current_subject=current_subject)

@app.route('/verify_passkey', methods=['POST'])
def verify_passkey():
    global current_subject, marked_students
    subject = request.form.get('subject')
    entered_key = request.form.get('passkey')
    config = load_config()
    correct_key = config.get('passkeys', {}).get(subject, "admin123")
    if entered_key == correct_key:
        current_subject = subject
        marked_students = set()
        return render_template('index.html', timetable=config['timetable'], start_cam=True, current_subject=current_subject)
    else:
        flash("Invalid Teacher Passkey! Access Denied.", "error")
        return redirect(url_for('index'))

@app.route('/stop_attendance')
def stop_attendance():
    global current_subject
    current_subject = None
    return redirect(url_for('index'))

@app.route('/video_feed')
def video_feed():
    return Response(gen_attendance_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/configure_timetable', methods=['GET', 'POST'])
def configure_timetable():
    config = load_config()
    if request.method == 'POST':
        updated_timetable = []
        updated_passkeys = {}
        
        slots = request.form.getlist('time_slot')
        mondays = request.form.getlist('monday')
        tuesdays = request.form.getlist('tuesday')
        wednesdays = request.form.getlist('wednesday')
        thursdays = request.form.getlist('thursday')
        fridays = request.form.getlist('friday')
        saturdays = request.form.getlist('saturday')
        
        for i in range(len(slots)):
            slot_title = slots[i].strip()
            if not slot_title: continue
            updated_timetable.append({
                "slot": slot_title,
                "days": {
                    "Monday": mondays[i],
                    "Tuesday": tuesdays[i],
                    "Wednesday": wednesdays[i],
                    "Thursday": thursdays[i],
                    "Friday": fridays[i],
                    "Saturday": saturdays[i]
                }
            })
            
        sub_names = request.form.getlist('subject_name')
        sub_keys = request.form.getlist('subject_key')
        for j, name in enumerate(sub_names):
            if name.strip() and name != "—" and name != "Lunch Break":
                updated_passkeys[name.strip()] = sub_keys[j]

        config['timetable'] = updated_timetable
        config['passkeys'] = updated_passkeys
        save_config(config)
        
        flash("Timetable & Passkeys Saved Successfully!", "success")
        return redirect(url_for('index'))

    return render_template('configure_timetable.html', timetable=config['timetable'], passkeys=config['passkeys'])

@app.route('/view_students')
def view_students_route():
    students = []
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row: students.append({"id": row[0], "name": row[1]})
    return render_template('view_students.html', students=students)

@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        student_id = request.form['student_id']
        student_name = request.form['student_name']
        with open(CSV_FILE, "a", newline="") as f: csv.writer(f).writerow([student_id, student_name])
        detector = cv2.CascadeClassifier(CASCADE_PATH)
        cam = cv2.VideoCapture(0)
        count = 0
        while count < 50:
            ret, img = cam.read()
            if not ret: break
            faces = detector.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 1.3, 5)
            for (x, y, w, h) in faces:
                count += 1
                cv2.imwrite(f"{DATASET_PATH}/User.{student_id}.{count}.jpg", img[y:y+h, x:x+w])
            if cv2.waitKey(1) == ord('q'): break
        cam.release()
        return redirect(url_for('train_model'))
    return render_template('add_student.html')

# Background Training logic kept for auto-redirects from adding or removing students
@app.route('/train')
def train_model():
    if os.path.exists(DATASET_PATH) and len(os.listdir(DATASET_PATH)) > 0:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        faces, ids = [], []
        for file in os.listdir(DATASET_PATH):
            if file.endswith(".jpg"):
                faces.append(np.array(Image.open(os.path.join(DATASET_PATH, file)).convert('L'), 'uint8'))
                ids.append(int(file.split(".")[1]))
        recognizer.train(faces, np.array(ids))
        if not os.path.exists(TRAINER_DIR): os.makedirs(TRAINER_DIR)
        recognizer.save(TRAINER_PATH)
    return redirect(url_for('index'))

@app.route('/delete_student/<student_id>')
def delete_student(student_id):
    rows = []
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        rows.append(next(reader))
        for row in reader:
            if row and row[0] != str(student_id): rows.append(row)
    with open(CSV_FILE, "w", newline="") as f: csv.writer(f).writerows(rows)
    if os.path.exists(DATASET_PATH):
        for file in os.listdir(DATASET_PATH):
            if file.startswith(f"User.{student_id}."): os.remove(os.path.join(DATASET_PATH, file))
    return redirect(url_for('train_model'))

@app.route('/view_attendance', methods=['GET'])
def view_attendance():
    attendance_records, subjects, dates = [], set(), set()
    if os.path.exists(ATTENDANCE_FILE):
        with open(ATTENDANCE_FILE, "r") as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if row and len(row) >= 5:
                    attendance_records.append({"id": row[0], "name": row[1], "subject": row[2], "date": row[3], "time": row[4]})
                    subjects.add(row[2])
                    dates.add(row[3])
    fs, fd, fsearch = request.args.get('subject', ''), request.args.get('date', ''), request.args.get('search', '').lower()
    filtered = [r for r in attendance_records if (not fs or r['subject'] == fs) and (not fd or r['date'] == fd) and (not fsearch or fsearch in r['name'].lower() or fsearch in r['id'])]
    return render_template('view_attendance.html', attendance=filtered, subjects=sorted(list(subjects)), dates=sorted(list(dates)), selected_subject=fs, selected_date=fd, search_query=fsearch)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
