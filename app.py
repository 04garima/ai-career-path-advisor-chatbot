from flask import Flask, render_template, request, jsonify
import json
import os
import re

app = Flask(__name__)

# ── Load career data ──────────────────────────────────────────────────────────
BASE_DIR  = os.path.abspath(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "careers.json")

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(
        f"\n\n[PathBot] careers.json not found at: {DATA_PATH}\n"
        "Make sure the 'data' folder and 'careers.json' file are inside the same "
        "directory as app.py.\n"
    )

with open(DATA_PATH, "r", encoding="utf-8") as f:
    CAREER_DATA = json.load(f)["careers"]

# ── Conversation state (in-memory per session via simple dict keyed by sid) ───
# For a minor project a global dict is perfectly fine.
sessions = {}

# ── Conversation flow definition ─────────────────────────────────────────────
FLOW = [
    {
        "id": "greeting",
        "bot": (
            "Hey there! 👋  I'm <strong>PathBot</strong> — your personal AI Career Advisor.<br><br>"
            "I'll ask you a few quick questions about your interests and skills, then suggest the "
            "best-fit career paths just for you. Ready? Let's go! 🚀<br><br>"
            "First — <strong>what subjects do you enjoy the most?</strong><br>"
            "<em>(e.g. Math, Coding, Design, Business, Science, Writing, etc.)</em>"
        ),
        "key": "subjects",
    },
    {
        "id": "skills",
        "bot": (
            "Great choice(s)! 💡<br><br>"
            "Now tell me — <strong>what are your strongest skills?</strong><br>"
            "<em>(e.g. Problem solving, Creativity, Communication, Logical thinking, Teamwork, Research, etc.)</em>"
        ),
        "key": "skills",
    },
    {
        "id": "work_type",
        "bot": (
            "Awesome! Almost there 🎯<br><br>"
            "What kind of work environment excites you the most?<br>"
            "<strong>Technical</strong> (building systems/code) · "
            "<strong>Creative</strong> (design/content) · "
            "<strong>Management</strong> (leading teams) · "
            "<strong>Research</strong> (analysis/data)"
        ),
        "key": "work_type",
    },
]

# ── Keyword scoring engine ────────────────────────────────────────────────────

def score_careers(user_data: dict) -> list[dict]:
    """
    Score every career against user answers and return top matches sorted by score.
    """
    text_blob = " ".join([
        user_data.get("subjects", ""),
        user_data.get("skills", ""),
        user_data.get("work_type", ""),
    ]).lower()

    scores = {}
    for career_id, career in CAREER_DATA.items():
        score = 0
        for kw in career.get("keywords", []):
            if kw.lower() in text_blob:
                score += 2  # exact keyword match worth 2 points
        # Partial substring matching for longer phrases
        for kw in career.get("keywords", []):
            words = kw.lower().split()
            for word in words:
                if len(word) > 3 and word in text_blob:
                    score += 1
        # Bonus: work-type direct match
        wt = user_data.get("work_type", "").lower()
        if career.get("work_type", "") and career["work_type"] in wt:
            score += 4
        scores[career_id] = score

    # Sort descending; return top-3
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top = [CAREER_DATA[cid] for cid, sc in ranked[:3] if sc > 0]

    # Fallback: if nothing scored, return top-3 by order
    if not top:
        top = list(CAREER_DATA.values())[:3]

    return top


def build_recommendation_html(careers: list[dict]) -> str:
    """Build a rich HTML string for the recommendation response."""
    intro = (
        "🎉 Based on your answers, here are your <strong>top career matches</strong>!<br><br>"
    )
    cards = []
    for c in careers:
        resources_html = "".join(
            f'<li><a href="{r["url"]}" target="_blank">{r["name"]}</a></li>'
            for r in c["resources"][:3]
        )
        skills_html = ", ".join(c["required_skills"][:4])
        tools_html = ", ".join(c["tools"][:5])
        card = (
            f'<div class="career-card">'
            f'<div class="career-header">{c["emoji"]} <strong>{c["title"]}</strong></div>'
            f'<p class="career-desc">{c["description"]}</p>'
            f'<div class="career-detail"><span class="label">🛠 Skills needed:</span> {skills_html}</div>'
            f'<div class="career-detail"><span class="label">⚙️ Tools to learn:</span> {tools_html}</div>'
            f'<div class="career-detail"><span class="label">💰 Salary range:</span> {c["salary_range"]}</div>'
            f'<div class="career-detail"><span class="label">📚 Start learning:</span><ul class="resource-list">{resources_html}</ul></div>'
            f'</div>'
        )
        cards.append(card)

    outro = (
        "<br>Feel free to type <strong>more</strong> to explore another career, "
        "or hit <strong>reset</strong> to start fresh! 💫"
    )
    return intro + "".join(cards) + outro


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(force=True)
    sid = payload.get("session_id", "default")
    user_msg = payload.get("message", "").strip()

    # ── Reset command ─────────────────────────────────────────────────────────
    if user_msg.lower() in ("reset", "restart", "start over", "new chat"):
        sessions.pop(sid, None)
        return jsonify({
            "reply": (
                "🔄 Chat reset! Let's start fresh.<br><br>"
                "Hey again! 👋 I'm <strong>PathBot</strong>.<br>"
                "Tell me — <strong>what subjects do you enjoy the most?</strong><br>"
                "<em>(e.g. Math, Coding, Design, Business, etc.)</em>"
            ),
            "step": 0,
        })

    # ── Init session ──────────────────────────────────────────────────────────
    if sid not in sessions:
        sessions[sid] = {"step": 0, "data": {}}

    session = sessions[sid]
    step = session["step"]

    # ── Already gave recommendation ───────────────────────────────────────────
    if step >= len(FLOW):
        # User is typing after recommendation — offer to re-explore
        keywords_in_msg = any(
            kw in user_msg.lower()
            for c in CAREER_DATA.values()
            for kw in c.get("keywords", [])
        )
        if keywords_in_msg or len(user_msg) > 8:
            session["data"]["extra"] = user_msg
            careers = score_careers(session["data"])
            reply = build_recommendation_html(careers)
        else:
            reply = (
                "I've already given your career recommendations above! 😊<br>"
                "Type <strong>reset</strong> to start over, or describe more about your interests "
                "and I'll refine the suggestions."
            )
        return jsonify({"reply": reply, "step": step})

    # ── Store user's answer for current step ──────────────────────────────────
    current_key = FLOW[step]["key"]
    session["data"][current_key] = user_msg
    session["step"] += 1
    step = session["step"]

    # ── More questions to ask ─────────────────────────────────────────────────
    if step < len(FLOW):
        reply = FLOW[step]["bot"]
        return jsonify({"reply": reply, "step": step})

    # ── All questions answered — generate recommendation ──────────────────────
    careers = score_careers(session["data"])
    reply = build_recommendation_html(careers)
    return jsonify({"reply": reply, "step": step})


@app.route("/init", methods=["GET"])
def init_chat():
    """Return the opening message for a fresh session."""
    return jsonify({"reply": FLOW[0]["bot"], "step": 0})


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
