import streamlit as st
from openai import OpenAI
import json
import os

# --- Initialize OpenRouter (Free LLM Access) ---
client = OpenAI(
    api_key=st.secrets["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1"
)

# File to store updates
UPDATES_FILE = "daily_updates.json"

# Load updates
if os.path.exists(UPDATES_FILE):
    with open(UPDATES_FILE, "r") as f:
        daily_updates = json.load(f)
else:
    daily_updates = {"portions": [], "tests": []}

# --- Allowed usernames and corresponding student names ---
allowed_parents = {
    "raynamariam": "Rayna",
    "chandanasaji": "Chandana",
    "aaronshiju": "Aaron",
    "abhiramks": "Abhiram",
    "albinptiju": "Albin"
}

# --- Parent Login ---
st.title("🎓 EduChat")
username = st.text_input("Enter your username (parent):", key="login_username")

if username:
    uname = username.lower()
    if uname in allowed_parents:
        student_name = allowed_parents[uname]
        st.subheader(f"👋 Hello {student_name}'s Parent! What would you like to know?")

        # --- Parent Question ---
        question = st.text_input("Ask about school updates:", key="parent_question")
        if st.button("Ask", key="ask_button"):
            context = f"""
            Today's updates:
            Portions covered: {', '.join(daily_updates['portions'])}
            Upcoming tests: {', '.join(daily_updates['tests'])}
            Parent Question: {question}
            """
            response = client.chat.completions.create(
                model="mistralai/mistral-7b-instruct",
                messages=[
                    {"role": "system", "content": "You are a helpful school assistant for parents."},
                    {"role": "user", "content": context}
                ]
            )
            answer = response.choices[0].message.content
            st.success(answer)
    else:
        st.error("❌ Not a student or wrong classroom.")

# --- Teacher/Admin Update Section ---
st.sidebar.title("🔑 Teacher/Admin Updates")
admin_pass = st.sidebar.text_input("Enter admin password:", type="password", key="admin_pass")

if admin_pass == "admin123":  # Simple password (can improve later)
    st.sidebar.subheader("Update Daily Info")
    portion = st.sidebar.text_input("Add portion taught today:", key="portion_input")
    test = st.sidebar.text_input("Add upcoming test:", key="test_input")
    if st.sidebar.button("Save Update", key="save_update_button"):
        if portion:
            daily_updates["portions"].append(portion)
        if test:
            daily_updates["tests"].append(test)
        with open(UPDATES_FILE, "w") as f:
            json.dump(daily_updates, f)
        st.sidebar.success("Updates saved successfully!")
else:
    if admin_pass:
        st.sidebar.error("Incorrect password.")
