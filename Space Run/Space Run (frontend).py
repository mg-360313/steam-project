import streamlit as st
import requests
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
ctx = get_script_run_ctx()
from typing import List

API_BASE = "http://localhost:8000"  # Change if FastAPI runs elsewhere

def register(username):
    r = requests.post(f"{API_BASE}/register", json={"username": username})
    r.raise_for_status()
    return r.json()

def get_user(username):
    r = requests.get(f"{API_BASE}/user/{username}")
    r.raise_for_status()
    return r.json()

def save_score(username, score):
    r = requests.post(f"{API_BASE}/save_score", json={"username": username, "score": score})
    r.raise_for_status()
    return r.json()

def purchase(username, item_type, item_name):
    r = requests.post(f"{API_BASE}/purchase", json={
        "username": username,
        "item_type": item_type,
        "item_name": item_name
    })
    r.raise_for_status()
    return r.json()

def get_leaderboard():
    r = requests.get(f"{API_BASE}/leaderboard")
    r.raise_for_status()
    return r.json()

st.set_page_config(page_title="Space Run", page_icon="🚀")
st.title(" Space Run")

if "username" not in st.session_state:
    st.session_state.username = ""
if "user" not in st.session_state:
    st.session_state.user = None

def login():
    st.session_state.user = register(st.session_state.username)

if not st.session_state.user:
    st.subheader("Login or Register")
    st.text_input("Username", key="username")
    if st.button("Login/Register"):
        try:
            login()
            st.success(f"Welcome, {st.session_state.username}!")
        except Exception as e:
            st.error(f"Error: {e}")
    st.write("---")
    st.subheader("Leaderboard")
    try:
        leaderboard = get_leaderboard()
        for i, user in enumerate(leaderboard, 1):
            st.write(f"{i}. **{user['username']}** - {user['high_score']} points")
    except Exception:
        st.info("Leaderboard unavailable.")
else:
    user = st.session_state.user
    st.sidebar.title("Profile")
    st.sidebar.write(f"**User:** {user['username']}")
    st.sidebar.write(f"**High Score:** {user['high_score']}")
    st.sidebar.write(f"**Stars:** {user['stars']}")
    st.sidebar.write(f"**Unlocked Characters:** {', '.join(user['unlocked_characters'])}")
    st.sidebar.write(f"**Powerups:** {', '.join(user['purchased_powerups'])}")
    if st.sidebar.button("Log Out"):
        st.session_state.user = None
        st.session_state.username = ""

    st.header("Submit Score")
    score = st.number_input("Enter score:", min_value=1, value=1, step=1)
    if st.button("Save Score"):
        try:
            st.session_state.user = save_score(user["username"], int(score))
            st.success("Score saved!")
        except Exception as e:
            st.error(f"Error: {e}")

    st.header("Purchase Items")
    item_type = st.selectbox("Type", ["character", "powerup"])
    if item_type == "character":
        options = ["Alien", "Robot"]
    else:
        options = ["Shield", "Double Jump", "Speed Boost", "Magnet"]
    item_name = st.selectbox("Item", options)
    if st.button("Purchase"):
        try:
            st.session_state.user = purchase(user["username"], item_type, item_name)
            st.success(f"Purchased {item_name}!")
        except Exception as e:
            st.error(f"Purchase failed: {e}")

    st.header("Leaderboard")
    try:
        leaderboard = get_leaderboard()
        for i, u in enumerate(leaderboard, 1):
            lead = f"{i}. **{u['username']}** - {u['high_score']} points"
            if u["username"] == user["username"]:
                st.write(f":star: {lead}")
            else:
                st.write(lead)
    except Exception:
        st.info("Leaderboard unavailable.")

    if st.button("Refresh Profile"):
        try:
            st.session_state.user = get_user(user["username"])
            st.success("Profile refreshed")
        except Exception as e:
            st.error(f"Error: {e}")