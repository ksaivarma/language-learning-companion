import json
import os
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from click import style
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from gtts import gTTS
from google import genai

load_dotenv()

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DATA_FILE = DATA_DIR / "words.json"
DATA_DIR.mkdir(exist_ok=True)

LANGUAGES = ["English", "Hindi", "Telugu", "Spanish", "French", "Other"]
CATEGORIES = ["Daily Use", "Education", "Travel", "Technology", "Food", "Work", "Other"]


def load_data():
    if not DATA_FILE.exists():
        return {"words": [], "daily_goal": 5, "activity": {}}
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        data.setdefault("words", [])
        data.setdefault("daily_goal", 5)
        data.setdefault("activity", {})
        return data
    except (json.JSONDecodeError, OSError):
        return {"words": [], "daily_goal": 5, "activity": {}}


def save_data():
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def today_key():
    return date.today().isoformat()


def mark_activity():
    key = today_key()
    data["activity"][key] = data["activity"].get(key, 0) + 1
    save_data()


def get_streak():
    activity_days = set(data["activity"].keys())
    current = date.today()
    if current.isoformat() not in activity_days:
        current -= timedelta(days=1)
    streak = 0
    while current.isoformat() in activity_days:
        streak += 1
        current -= timedelta(days=1)
    return streak


def generate_ai_content(word, meaning, language, category):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "Add your Gemini API key to the .env file to enable AI generation."

    try:
        client = genai.Client(api_key=api_key)
        prompt = f"""
        You are a friendly language-learning tutor.
        Target language: {language}
        Word: {word}
        Meaning: {meaning}
        Category: {category}

        Return exactly:
        Example 1: one simple, natural sentence using the word.
        Example 2: a different simple, natural sentence using the word.
        Memory tip: one short, memorable tip to remember the word.
        Keep explanations beginner-friendly.
        """
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text, None
    except Exception as exc:
        return None, f"Gemini could not generate content: {exc}"


def find_word(word_id):
    return next((w for w in data["words"] if w["id"] == word_id), None)


def due_words():
    now = datetime.now()
    return [
        w for w in data["words"]
        if datetime.fromisoformat(w.get("due_at", now.isoformat())) <= now
    ]


def start_quiz():
    candidates = due_words()
    if not candidates:
        candidates = data["words"][:]
    random.shuffle(candidates)
    st.session_state.quiz_queue = [w["id"] for w in candidates]
    st.session_state.quiz_retries = {}
    st.session_state.quiz_score = 0
    st.session_state.quiz_answered = 0
    st.session_state.quiz_started = True


def finish_review(word, correct):
    now = datetime.now()
    word["reviews"] = word.get("reviews", 0) + 1
    word["last_reviewed"] = now.isoformat()
    if correct:
        word["correct"] = word.get("correct", 0) + 1
        word["level"] = min(5, word.get("level", 0) + 1)
        intervals = [1, 2, 4, 7, 14, 30]
        days = intervals[word["level"]]
        word["due_at"] = (now + timedelta(days=days)).isoformat()
        st.session_state.quiz_score += 1
    else:
        word["level"] = 0
        word["due_at"] = now.isoformat()
        retries = st.session_state.quiz_retries.get(word["id"], 0)
        if retries < 1:
            st.session_state.quiz_queue.append(word["id"])
            st.session_state.quiz_retries[word["id"]] = retries + 1
    st.session_state.quiz_answered += 1
    mark_activity()
    save_data()


st.set_page_config(
    page_title="Language Learning Companion",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Main application background */
    .stApp {
        background: linear-gradient(135deg, #0f172a, #1e3a8a);
        color: #ffffff;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    /* Sidebar text */
    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        color: #111827;
        padding: 18px;
        border-radius: 14px;
        border: 1px solid #dbeafe;
    }

    /* Vocabulary cards */
    .word-card {
        background-color: #ffffff;
        color: #111827;
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 10px;
    }

    /* Headings */
    h1, h2, h3 {
        color: #ffffff;
    }

    /* Input boxes */
    input, textarea {
        background-color: #ffffff !important;
        color: #111827 !important;
    }

    /* Buttons */
    .stButton button {
        background-color: #2563eb;
        color: white;
        border-radius: 10px;
        border: none;
    }

    .stButton button:hover {
        background-color: #1d4ed8;
        color: white;
    }
</style>
""", unsafe_allow_html=True)




data = load_data()

with st.sidebar:
    st.title("📚 Language Buddy")
    st.caption("Your personal vocabulary trainer")
    page = st.radio(
        "Navigation",
        ["🏠 Dashboard", "➕ Add Vocabulary", "📖 My Words", "🧠 Practice Quiz", "📊 Progress"]
    )
    st.divider()
    st.subheader("Daily learning goal")
    new_goal = st.number_input(
        "Words to practise each day",
        min_value=1, max_value=100,
        value=int(data["daily_goal"]), step=1
    )
    if new_goal != data["daily_goal"]:
        data["daily_goal"] = int(new_goal)
        save_data()
    st.caption("Your data is saved locally in data/words.json.")

if page == "🏠 Dashboard":
    st.markdown("""
    <div class="hero">
      <h1>Language Learning Companion</h1>
      <p>Learn a new word every day. Build your vocabulary, one step at a time.</p>
    </div>
    """, unsafe_allow_html=True)

    today_count = data["activity"].get(today_key(), 0)
    total_words = len(data["words"])
    due_count = len(due_words())
    streak = get_streak()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📚 Total words", total_words)
    c2.metric("🧠 Words due", due_count)
    c3.metric("🔥 Current streak", f"{streak} days")
    c4.metric("🎯 Today's practice", f"{today_count}/{data['daily_goal']}")

    progress = min(today_count / max(1, data["daily_goal"]), 1.0)
    st.subheader("Today's goal")
    st.progress(progress)
    st.caption(f"{today_count} learning activities completed out of {data['daily_goal']}.")

    st.subheader("Quick actions")
    a, b, c = st.columns(3)
    with a:
        if st.button("➕ Add a new word", use_container_width=True):
            st.session_state.go_add = True
            st.rerun()
    with b:
        if st.button("🧠 Start practising", use_container_width=True):
            start_quiz()
            st.session_state.go_quiz = True
            st.rerun()
    with c:
        if st.button("📊 View progress", use_container_width=True):
            st.session_state.go_progress = True
            st.rerun()

    if st.session_state.pop("go_add", False):
        st.info("Choose 'Add Vocabulary' from the sidebar to add a word.")
    if st.session_state.pop("go_quiz", False):
        st.info("Choose 'Practice Quiz' from the sidebar to continue.")
    if st.session_state.pop("go_progress", False):
        st.info("Choose 'Progress' from the sidebar to view your chart.")

    st.subheader("Recently added words")
    if data["words"]:
        for word in reversed(data["words"][-5:]):
            st.markdown(
                f"""<div class="word-card"><b>{word['word']}</b>
                <span class="small-muted"> · {word['language']} · {word['category']}</span>
                <br>{word['meaning']}</div>""",
                unsafe_allow_html=True
            )
    else:
        st.info("You have not added any words yet. Open 'Add Vocabulary' to begin.")

elif page == "➕ Add Vocabulary":
    st.title("➕ Add New Vocabulary")
    st.write("Save a word, its meaning, and its category.")
    with st.form("add_word_form", clear_on_submit=True):
        word = st.text_input("Word *", placeholder="Example: Curious")
        meaning = st.text_area("Meaning *", placeholder="Wanting to know or learn something")
        col1, col2 = st.columns(2)
        with col1:
            language = st.selectbox("Language", LANGUAGES)
        with col2:
            category = st.selectbox("Category", CATEGORIES)
        submitted = st.form_submit_button("Save Word", type="primary", use_container_width=True)

    if submitted:
        if not word.strip() or not meaning.strip():
            st.error("Please enter both a word and its meaning.")
        elif any(w["word"].casefold() == word.strip().casefold()
                 and w["language"] == language for w in data["words"]):
            st.warning("This word is already in your vocabulary for that language.")
        else:
            new_word = {
                "id": str(int(datetime.now().timestamp() * 1000000)),
                "word": word.strip(),
                "meaning": meaning.strip(),
                "language": language,
                "category": category,
                "created_at": datetime.now().isoformat(),
                "due_at": datetime.now().isoformat(),
                "level": 0,
                "reviews": 0,
                "correct": 0
            }
            data["words"].append(new_word)
            save_data()
            st.success(f"'{word.strip()}' was saved successfully!")

    st.divider()
    st.subheader("✨ Gemini AI: Example sentences and memory tip")
    if data["words"]:
        selected_id = st.selectbox(
            "Choose a saved word",
            options=[w["id"] for w in data["words"]],
            format_func=lambda x: next(w["word"] for w in data["words"] if w["id"] == x)
        )
        if st.button("Generate with Gemini", type="primary"):
            selected = find_word(selected_id)
            with st.spinner("Gemini is preparing examples and a memory tip..."):
                result, error = generate_ai_content(
                    selected["word"], selected["meaning"],
                    selected["language"], selected["category"]
                )
            if result:
                selected["ai_content"] = result
                save_data()
                st.success("AI learning content generated!")
                st.markdown(result)
            else:
                st.warning(error)
                st.info(
                    "You can still use the vocabulary trainer without Gemini. "
                    "Add a GEMINI_API_KEY in your .env file to enable this feature."
                )
        selected = find_word(selected_id)
        if selected.get("ai_content"):
            st.markdown("**Previously generated content**")
            st.markdown(selected["ai_content"])
    else:
        st.info("Add at least one word before generating AI examples.")

elif page == "📖 My Words":
    st.title("📖 My Vocabulary")
    if not data["words"]:
        st.info("No words saved yet. Add your first word.")
    else:
        search = st.text_input("Search words or meanings")
        language_filter = st.selectbox("Filter by language", ["All"] + LANGUAGES)
        filtered = data["words"]
        if search:
            filtered = [
                w for w in filtered
                if search.casefold() in w["word"].casefold()
                or search.casefold() in w["meaning"].casefold()
            ]
        if language_filter != "All":
            filtered = [w for w in filtered if w["language"] == language_filter]

        st.caption(f"Showing {len(filtered)} word(s)")
        for w in filtered:
            with st.expander(f"{w['word']} — {w['meaning']}"):
                st.write(f"**Language:** {w['language']}")
                st.write(f"**Category:** {w['category']}")
                st.write(f"**Review level:** {w.get('level', 0)}")
                if w.get("ai_content"):
                    st.markdown(w["ai_content"])
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🔊 Hear pronunciation", key=f"audio_{w['id']}"):
                        try:
                            tts_language = {
                                "English": "en", "Hindi": "hi", "Telugu": "te",
                                "Spanish": "es", "French": "fr"
                            }.get(w["language"], "en")
                            audio_path = APP_DIR / f"speech_{w['id']}.mp3"
                            gTTS(text=w["word"], lang=tts_language).save(str(audio_path))
                            st.audio(str(audio_path))
                        except Exception as exc:
                            st.error(f"Pronunciation is unavailable: {exc}")
                with col2:
                    if st.button("🗑️ Delete word", key=f"delete_{w['id']}"):
                        data["words"] = [item for item in data["words"] if item["id"] != w["id"]]
                        save_data()
                        st.rerun()

elif page == "🧠 Practice Quiz":
    st.title("🧠 Vocabulary Practice")
    st.write("Choose the correct meaning. Words you miss can return again during the session.")
    if not data["words"]:
        st.info("Add vocabulary first, then come back for a quiz.")
    else:
        if not st.session_state.get("quiz_started", False):
            st.write(f"There are **{len(due_words())}** word(s) ready for review.")
            if st.button("Start Quiz", type="primary"):
                start_quiz()
                st.rerun()
        else:
            queue = st.session_state.get("quiz_queue", [])
            if not queue:
                st.success(
                    f"Quiz complete! Score: {st.session_state.quiz_score} "
                    f"correct out of {st.session_state.quiz_answered} attempts."
                )
                if st.button("Practise again"):
                    st.session_state.quiz_started = False
                    st.rerun()
            else:
                current_id = queue[0]
                current = find_word(current_id)
                if current is None:
                    st.session_state.quiz_queue.pop(0)
                    st.rerun()
                else:
                    st.progress(
                        (st.session_state.quiz_answered + 1) /
                        max(1, st.session_state.quiz_answered + len(queue))
                    )
                    st.subheader(f"What is the meaning of: **{current['word']}**?")
                    st.caption(f"Language: {current['language']} · Category: {current['category']}")
                    other_meanings = [
                        w["meaning"] for w in data["words"]
                        if w["id"] != current_id and w["meaning"] != current["meaning"]
                    ]
                    options = random.sample(other_meanings, min(3, len(other_meanings)))
                    options.append(current["meaning"])
                    random.shuffle(options)
                    with st.form(f"quiz_form_{current_id}_{st.session_state.quiz_answered}"):
                        answer = st.radio("Select your answer", options)
                        submitted = st.form_submit_button("Check answer", type="primary")
                    if submitted:
                        correct = answer == current["meaning"]
                        st.session_state.quiz_queue.pop(0)
                        finish_review(current, correct)
                        if correct:
                            st.success("Correct! Great work.")
                        else:
                            st.error(f"Not quite. Correct meaning: {current['meaning']}")
                        st.rerun()
                    st.caption(
                        f"Score so far: {st.session_state.quiz_score} correct · "
                        f"{st.session_state.quiz_answered} attempts"
                    )

elif page == "📊 Progress":
    st.title("📊 Your Learning Progress")
    total = len(data["words"])
    reviews = sum(w.get("reviews", 0) for w in data["words"])
    correct = sum(w.get("correct", 0) for w in data["words"])
    accuracy = round((correct / reviews) * 100, 1) if reviews else 0
    c1, c2, c3 = st.columns(3)
    c1.metric("Words learned", total)
    c2.metric("Quiz attempts", reviews)
    c3.metric("Accuracy", f"{accuracy}%")

    st.subheader("Last 7 days")
    days = [date.today() - timedelta(days=i) for i in range(6, -1, -1)]
    chart_data = pd.DataFrame({
        "Date": [d.strftime("%a %d") for d in days],
        "Learning activities": [
            data["activity"].get(d.isoformat(), 0) for d in days
        ]
    }).set_index("Date")
    st.bar_chart(chart_data)

    st.subheader("Daily goal")
    today_count = data["activity"].get(today_key(), 0)
    st.progress(min(today_count / max(1, data["daily_goal"]), 1.0))
    st.write(f"{today_count} / {data['daily_goal']} activities completed today.")
    st.write(f"🔥 Current streak: **{get_streak()} day(s)**")

    if data["words"]:
        st.subheader("Vocabulary by language")
        language_counts = pd.Series(
            [w["language"] for w in data["words"]]
        ).value_counts()
        st.bar_chart(language_counts)
