# Smart Attendance System using Face Recognition

## Project Overview

The Smart Attendance System is a web-based application developed using Python, Flask, and OpenCV that automates the attendance process using facial recognition technology. Instead of manually marking attendance, the system identifies registered students through a webcam and automatically records their attendance with the corresponding subject, date, and time.

The system also provides teacher authentication through subject-specific passkeys, timetable management, student management, and attendance report generation.

---

# Features

- Student Registration
- Automatic Face Image Capture
- Face Recognition using LBPH Algorithm
- Face Detection using Haar Cascade Classifier
- Automatic Attendance Marking
- Teacher Passkey Authentication
- Timetable Management
- Student Management
- Attendance Report Generation
- Search and Filter Attendance Records
- CSV-based Data Storage
- User-Friendly Flask Web Interface

---

# Technologies Used

## Programming Language

- Python 3

## Backend

- Flask

## Frontend

- HTML5
- CSS3

## Computer Vision

- OpenCV
- Haar Cascade Classifier
- LBPH Face Recognizer

## Libraries

- NumPy
- Pillow (PIL)
- CSV
- JSON
- Datetime
- OS

---

# Project Structure

```
Smart_Attendance_System/
│
├── app.py
├── students.csv
├── attendance.csv
├── timetable_config.json
├── haarcascade_frontalface_default.xml
│
├── dataset/
│      User.1.1.jpg
│      User.1.2.jpg
│      ...
│
├── trainer/
│      trainer.yml
│
├── templates/
│      index.html
│      add_student.html
│      view_students.html
│      view_attendance.html
│      configure_timetable.html
│
└── README.md
```

---

# System Requirements

## Hardware

- Intel Core i3 Processor or Higher
- Minimum 4 GB RAM
- Webcam
- 500 MB Free Storage

## Software

- Windows 10/11
- Python 3.x
- Visual Studio Code (Recommended)

---

# Installation

## Step 1

Clone or Download the project.

```
git clone <repository-link>
```

or simply download the project folder.

---

## Step 2

Install Python dependencies.

```
pip install flask
pip install opencv-contrib-python
pip install numpy
pip install pillow
```

---

## Step 3

Place the Haar Cascade XML file inside the project folder.

```
haarcascade_frontalface_default.xml
```

---

## Step 4

Run the application.

```
python app.py
```

---

## Step 5

Open your browser.

```
http://127.0.0.1:5000
```
---

# Conclusion

The Smart Attendance System provides an efficient and automated solution for attendance management using face recognition technology. By integrating Flask, OpenCV, Haar Cascade, and LBPH algorithms, the system accurately recognizes registered students and records attendance in real time. It minimizes manual effort, reduces attendance fraud, improves record management, and offers a secure and user-friendly interface. The project demonstrates the practical application of computer vision in educational institutions and can be extended with advanced AI and cloud-based technologies in the future.

---

# Author

**Project Title:** Smart Attendance System using Face Recognition

**Course:** M.Sc. Computer Science

**Academic Year:** 2025–2026

**Developed By:** Abhishek Bodakhe