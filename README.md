# 🤖 PathBot — AI Career Path Advisor Chatbot

> A conversational web application that helps college students discover the best-fit career paths based on their interests, skills, and work preferences.

---

## 📌 Project Overview

**PathBot** is a minor project built using Python (Flask), HTML, CSS, JavaScript, and Jinja2 templates.  
The chatbot guides students through a short 3-question conversation, then recommends personalised career paths from a curated dataset of 8 careers, complete with required skills, tools to learn, salary ranges, and beginner learning resources.

### Careers covered:
- 💻 Software Developer
- 📊 Data Scientist
- 🎨 UI/UX Designer
- 🧭 Product Manager
- 🤖 AI / ML Engineer
- 📣 Digital Marketer
- 🔐 Cybersecurity Analyst
- ☁️ Cloud Architect

---

## 🗂️ Folder Structure

```
career-chatbot-project/
│
├── app.py                  ← Flask backend (routes, chatbot logic, scoring engine)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
├── data/
│   └── careers.json        ← Career data: skills, tools, resources, salary ranges
│
├── templates/
│   └── index.html          ← Jinja2 HTML template (main UI)
│
└── static/
    ├── css/
    │   └── style.css       ← Dark neon theme, animations, responsive design
    └── js/
        └── script.js       ← AJAX fetch, typing animation, chips, scroll logic
```

---

## ⚙️ Setup Instructions (Step-by-Step for Beginners)

### Step 1 — Make sure Python is installed
```bash
python --version
# Should print Python 3.9 or higher
```

### Step 2 — Create a virtual environment
```bash
python -m venv venv
```

### Step 3 — Activate the virtual environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

> You'll see `(venv)` appear in your terminal — that means it's active.

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Run the application
```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 6 — Open in browser
Visit **http://127.0.0.1:5000** in any modern browser.

---

## 🖥️ How to Use the Chatbot

1. The chatbot greets you and asks **what subjects you enjoy** (e.g. Coding, Math, Design).
2. It asks about your **strongest skills** (e.g. problem solving, creativity).
3. It asks your **preferred work type** (technical / creative / management / research).
4. It instantly recommends **top 3 career matches** with skills, tools, salary, and learning resources.
5. Use the **suggestion chips** at the bottom to quickly input common interest categories.
6. Click the **↺ reset button** in the header to start a new session.

---

## 🧠 How the Chatbot Logic Works

The chatbot uses three techniques:

1. **Rule-based flow** — A predefined conversation flow (`FLOW` list in `app.py`) ensures questions are asked in the right order.
2. **Keyword matching** — User answers are compared against keyword lists stored in `careers.json` for each career. Every match adds to the career's score.
3. **Decision tree scoring** — A `score_careers()` function weights keyword matches and gives a bonus for direct work-type matches, then returns the top-3 highest-scoring careers.

Career data is loaded from `data/careers.json` at startup, making it easy to add or edit careers without touching Python code.

---

## 🎨 UI / Design Highlights

- **Dark cyberpunk theme** with animated neon glow backgrounds
- **Custom fonts**: Syne (display) + DM Sans (body)
- **Typing indicator** with bouncing dot animation
- **Smooth bubble animations** on every message
- **Suggestion chips** with hover effects
- **Fully responsive** — works on mobile and desktop

---

## 📋 Tech Stack

| Layer      | Technology            |
|------------|-----------------------|
| Backend    | Python 3, Flask 3.x   |
| Templating | Jinja2                |
| Frontend   | HTML5, CSS3, JS (ES6) |
| Data       | JSON                  |
| Fonts      | Google Fonts (CDN)    |

---

## 💬 Viva Presentation Points

- "This project demonstrates a full-stack web application using the Flask micro-framework."
- "The chatbot logic uses keyword scoring and a decision tree approach — no external AI APIs are required."
- "Career data is decoupled from the code via a JSON file, making the project easily extensible."
- "The frontend uses vanilla JavaScript with Fetch API for asynchronous communication with the Flask backend."
- "The UI is built with pure CSS featuring animations, CSS variables for theming, and responsive design."
- "Session state is maintained server-side using an in-memory dictionary keyed by a client-generated session ID."

---

## 📄 License

This project is created for educational purposes as a college minor project.
