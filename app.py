import os, time
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy.exc import OperationalError
from db import get_engine, list_conversations, create_conversation, fetch_messages, add_message, get_system_prompt, delete_conversation

load_dotenv()
st.set_page_config(page_title="Travel Planner Chat", page_icon="💬", layout="wide")
st.title("💬 Travel Planner Chat")

try:
    engine = get_engine()
    with engine.connect() as conn:
        conn.exec_driver_sql("SELECT 1")
    st.sidebar.success("DB connected ✅")
except OperationalError as e:
    st.sidebar.error(f"DB connection failed: {e}")
    st.stop()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def call_openai(messages):
    if not OPENAI_API_KEY:
        return "Demo mode: no API key set."
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"OpenAI error: {e}"

st.sidebar.header("Conversations")

def refresh_convos():
    st.session_state.convos = list_conversations(engine)

if "convos" not in st.session_state:
    refresh_convos()

with st.sidebar.form("new_convo"):
    default_title = f"Trip Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    title = st.text_input("Title", value=default_title)
    system_prompt = st.text_area("System prompt", value="You are a helpful travel planner AI.")
    create_btn = st.form_submit_button("Create")
    if create_btn:
        cid = create_conversation(engine, title, system_prompt)
        refresh_convos()
        st.session_state.active_cid = cid
        st.rerun()

if "active_cid" not in st.session_state and st.session_state.convos:
    st.session_state.active_cid = st.session_state.convos[0]["id"]

if st.session_state.convos:
    labels = [f"{c['id']} · {c['title']}" for c in st.session_state.convos]
    ids = [c["id"] for c in st.session_state.convos]
    idx = 0
    if "active_cid" in st.session_state and st.session_state.active_cid in ids:
        idx = ids.index(st.session_state.active_cid)
    chosen = st.sidebar.selectbox("Select", options=list(range(len(ids))), format_func=lambda i: labels[i], index=idx)
    st.session_state.active_cid = ids[chosen]
    colA, colB = st.sidebar.columns(2)
    if colA.button("Refresh"):
        refresh_convos()
        st.rerun()
    if colB.button("Delete"):
        delete_conversation(engine, st.session_state.active_cid)
        refresh_convos()
        st.session_state.pop("active_cid", None)
        st.rerun()
else:
    st.info("Create a conversation to start chatting.")
    st.stop()

active_cid = st.session_state.active_cid
system_prompt = get_system_prompt(engine, active_cid) or ""

# Show history
history = fetch_messages(engine, active_cid, limit=200)
for m in history:
    with st.chat_message(m["role"] if m["role"] in ["user","assistant"] else "assistant"):
        st.markdown(m["content"])

# Chat input
user_msg = st.chat_input("Your message...")
if user_msg:
    add_message(engine, active_cid, "user", user_msg)
    with st.chat_message("user"):
        st.markdown(user_msg)

    messages = []
    if system_prompt:
        messages.append({"role":"system","content":system_prompt})
    recent = fetch_messages(engine, active_cid, limit=40)
    for m in recent:
        role = m["role"] if m["role"] in ["user","assistant","system"] else "user"
        messages.append({"role": role, "content": m["content"]})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = call_openai(messages)
            st.markdown(reply)

    add_message(engine, active_cid, "assistant", reply)
    time.sleep(0.2)
    st.rerun()
