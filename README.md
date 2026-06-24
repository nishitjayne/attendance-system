# Face Recognition Attendance System

A Python + Flask web application that uses **face recognition** powered by OpenCV and a **K-Nearest Neighbors (KNN)** classifier to automatically mark student/employee attendance via a webcam. Attendance is saved to daily CSV files and displayed in a clean web UI.

---

## 📁 Project Structure

```
attendance-system/
│
├── app.py                  # Main Flask application
│
├── templates/
│   └── home.html           # Web UI template (Jinja2)
│
├── static/
│   └── faces/              # Registered user face images (auto-created, gitignored)
│
├── Attendance/             # Daily attendance CSV files (auto-created, gitignored)
│
├── mini.html               # AI for Good – informational HTML page
├── INDEX.HTML              # Online Food Shop – front-end project
├── CONTACT.HTML            # Online Food Shop – contact page
├── STYLESS                 # CSS for the food shop project
├── styles.css              # CSS for the AI for Good page
│
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
```

---

## ✨ Features

- 📷 **Real-time face detection** using OpenCV's Haar Cascade classifier
- 🤖 **Face recognition** via scikit-learn's KNeighborsClassifier (KNN)
- 📋 **Automatic attendance marking** — each person is recorded only once per day
- 📂 **Daily CSV logs** saved as `Attendance/Attendance-MM_DD_YY.csv`
- 🌐 **Flask web dashboard** to view today's attendance and register new users
- ➕ **Add new users** directly from the web interface (captures 10 face samples via webcam)

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.x |
| Web Framework | Flask |
| Computer Vision | OpenCV (`cv2`) |
| ML Classifier | scikit-learn (KNN) |
| Data Handling | pandas, NumPy |
| Model Persistence | joblib |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- A working webcam
- OpenCV Haar Cascade file (`haarcascade_frontalface_default.xml`)

### 1. Clone the Repository

```bash
git clone https://github.com/nishitjayne/attendance-system.git
cd attendance-system
```

### 2. Set Up a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the Haar Cascade

Download `haarcascade_frontalface_default.xml` from the OpenCV GitHub repository and place it in the project root:

```
https://github.com/opencv/opencv/blob/master/data/haarcascades/haarcascade_frontalface_default.xml
```

Or use the shortcut:

```bash
python -c "import cv2, shutil; shutil.copy(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml', '.')"
```

### 5. Run the Application

```bash
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

---

## 🖥️ Usage

### Register a New User

1. Enter the user's **name** and **roll/ID number** in the web form
2. Click **Add New User** — the webcam opens and captures **10 face samples**
3. The model is automatically **retrained** with the new user

### Mark Attendance

1. Click **Take Attendance** on the dashboard
2. The webcam opens and starts recognizing faces in real-time
3. Press **ESC** to stop — attendance is marked and shown in the table

### View Attendance

The home page displays today's attendance table with:
- **Name**
- **Roll Number**
- **Time** of check-in

---

## 📦 Requirements

Create `requirements.txt` with:

```
flask
opencv-python
scikit-learn
pandas
numpy
joblib
```

Install with:

```bash
pip install -r requirements.txt
```

---

## 📂 Other Projects in this Repository

This repo also contains some additional HTML/CSS mini-projects built as learning exercises:

| Project | Files | Description |
|---|---|---|
| **Online Food Shop** | `INDEX.HTML`, `CONTACT.HTML`, `STYLESS` | Responsive food ordering website with nav, product cards, and contact form |
| **AI for Good** | `mini.html`, `styles.css` | Informational page about AI applications in education, healthcare, and art |

---

## 🔒 Privacy & Security

- **Face images** are stored locally in `static/faces/` and are **gitignored** — never uploaded to GitHub
- **Attendance CSV files** are auto-generated and **gitignored**
- **Trained model** (`.pkl`) is generated locally and **gitignored**
- No API keys or secrets are used in this project

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

## 👤 Author

**Nishit Jain** — [@nishitjayne](https://github.com/nishitjayne)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
