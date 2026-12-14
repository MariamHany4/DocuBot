import time
import uuid
from datetime import datetime

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"
ACCENT = "#7357e8"

st.set_page_config(page_title="DocuBot", page_icon="📄", layout="centered")

# ---------------------------------------------------------------- state
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "ingested_files" not in st.session_state:
    st.session_state.ingested_files = []
if "dark" not in st.session_state:
    st.session_state.dark = False


# ---------------------------------------------------------------- theme
def inject_css(dark: bool):
    if dark:
        v = {
            "bg": "#0f0e17",
            "surface": "#1a1826",
            "text": "#ecebf5",
            "muted": "#9a97b0",
            "border": "#2c2940",
            "assistant": "#1c1a2b",
            "user": "linear-gradient(135deg,#7357e8,#5b8def)",
            "shadow": "0 4px 18px rgba(0,0,0,.35)",
            "hover": "#262339",
        }
    else:
        v = {
            "bg": "#f6f5fb",
            "surface": "#ffffff",
            "text": "#1f1b2e",
            "muted": "#6b6880",
            "border": "#e6e2f5",
            "assistant": "#ffffff",
            "user": "linear-gradient(135deg,#7357e8,#8f7bff)",
            "shadow": "0 4px 18px rgba(115,87,232,.10)",
            "hover": "#f0edff",
        }

    root = ":root{" + "".join(f"--{k}:{val};" for k, val in v.items()) + "}"

    css = """
    #MainMenu, footer {visibility:hidden;}
    [data-testid="stHeader"] {background:transparent;}
    .stApp {background:var(--bg);}
    .block-container {max-width:860px; padding-top:1.5rem; padding-bottom:7rem;}

    /* text */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] strong,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stCaptionContainer"] {color:var(--text);}
    [data-testid="stCaptionContainer"] {color:var(--muted);}

    /* sidebar */
    [data-testid="stSidebar"] {background:var(--surface); border-right:1px solid var(--border);}
    [data-testid="stSidebar"] hr {border-color:var(--border);}

    /* buttons */
    .stButton > button, .stDownloadButton > button {
        background:var(--surface); color:var(--text);
        border:1px solid var(--border); border-radius:14px;
        padding:.6rem .9rem; transition:all .18s ease; text-align:left;
        justify-content:flex-start;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background:var(--hover); border-color:#7357e8; color:#7357e8;
        transform:translateY(-1px); box-shadow:var(--shadow);
    }
    .stButton > button p, .stDownloadButton > button p {color:inherit !important;}

    /* file uploader */
    [data-testid="stFileUploaderDropzone"] {
        background:var(--bg); border:1.5px dashed var(--border); border-radius:14px;
    }
    [data-testid="stFileUploaderDropzone"] * {color:var(--muted) !important;}
    [data-testid="stFileUploaderDropzone"] button {
        background:var(--surface); border:1px solid var(--border); color:var(--text) !important;
    }

    /* chat bubbles */
    [data-testid="stChatMessage"] {
        background:var(--assistant); border:1px solid var(--border);
        border-radius:18px; padding:14px 18px; margin-bottom:14px;
        box-shadow:var(--shadow); animation:pop .25s ease;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background:var(--user); border:none; flex-direction:row-reverse;
        margin-left:14%;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) * {
        color:#fff !important; text-align:right;
    }
    [data-testid="stChatMessageAvatarAssistant"] {
        background:linear-gradient(135deg,#7357e8,#a78bfa); color:#fff;
    }
    [data-testid="stChatMessageAvatarUser"] {
        background:rgba(255,255,255,.22); color:#fff;
    }
    @keyframes pop {from {opacity:0; transform:translateY(6px);} to {opacity:1; transform:none;}}

    /* code blocks inside answers */
    [data-testid="stChatMessage"] code {background:var(--hover); color:#7357e8; border-radius:6px;}

    /* chat input */
    [data-testid="stBottom"], [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {background:var(--bg);}
    [data-testid="stChatInput"] {
        background:var(--surface); border:1px solid var(--border);
        border-radius:18px; box-shadow:var(--shadow);
    }
    [data-testid="stChatInput"] > div {background:var(--surface);}
    [data-testid="stChatInput"] textarea {color:var(--text); background:transparent;}
    [data-testid="stChatInput"] textarea::placeholder {color:var(--muted);}

    /* hero */
    .hero {text-align:center; padding:2.2rem 0 1.4rem;}
    .hero .logo {
        width:76px; height:76px; margin:0 auto 14px; border-radius:22px;
        background:linear-gradient(135deg,#7357e8,#a78bfa);
        display:flex; align-items:center; justify-content:center;
        box-shadow:0 10px 30px rgba(115,87,232,.45);
    }
    .hero h1 {
        font-size:2.3rem; margin:0; font-weight:800;
        background:linear-gradient(90deg,#7357e8,#5b8def);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    }
    .hero p {color:var(--muted) !important; margin-top:6px; font-size:1.02rem;}

    /* top bar */
    .topbar {
        display:flex; align-items:center; gap:12px; padding:10px 16px; margin-bottom:18px;
        background:var(--surface); border:1px solid var(--border);
        border-radius:16px; box-shadow:var(--shadow);
    }
    .topbar .mini {
        width:38px; height:38px; border-radius:12px;
        background:linear-gradient(135deg,#7357e8,#a78bfa);
        display:flex; align-items:center; justify-content:center;
    }
    .topbar .title {font-weight:700; color:var(--text); line-height:1.1;}
    .topbar .sub {font-size:.78rem; color:var(--muted);}
    .pill {
        margin-left:auto; display:flex; align-items:center; gap:7px;
        font-size:.8rem; padding:5px 12px; border-radius:999px;
        border:1px solid var(--border); color:var(--muted); background:var(--bg);
    }
    .dot {width:9px; height:9px; border-radius:50%;}
    .dot.on {background:#22c55e; box-shadow:0 0 0 4px rgba(34,197,94,.18);}
    .dot.off {background:#ef4444; box-shadow:0 0 0 4px rgba(239,68,68,.18);}

    .filechip {
        display:flex; align-items:center; gap:8px; padding:8px 10px; margin-bottom:6px;
        background:var(--bg); border:1px solid var(--border); border-radius:12px;
        font-size:.85rem; color:var(--text); overflow:hidden;
    }
    .filechip span.n {white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}
    """
    st.markdown(f"<style>{root}{css}</style>", unsafe_allow_html=True)


LOGO_SVG = """
<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="white"
     stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>
  <path d="M14 3v5h5"/>
  <path d="M9 13h6M9 17h4"/>
</svg>
"""

FILE_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#7357e8" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/>'
    '<path d="M14 3v5h5"/></svg>'
)


# ---------------------------------------------------------------- backend
@st.cache_data(ttl=8)
def backend_online() -> bool:
    try:
        return requests.get(f"{API_URL}/openapi.json", timeout=1.5).ok
    except Exception:
        return False


def ask_backend(message: str) -> str:
    try:
        r = requests.post(
            f"{API_URL}/chat/",
            json={"session_id": st.session_state.session_id, "message": message},
            timeout=180,
        )
        r.raise_for_status()
        return r.json()["response"]
    except Exception as e:
        return f"⚠️ Sorry, I couldn't reach the server. Details: `{e}`"


def upload_pdf(file) -> bool:
    try:
        r = requests.post(
            f"{API_URL}/uploadfile/",
            files={"file": (file.name, file.getvalue(), "application/pdf")},
            timeout=600,
        )
        r.raise_for_status()
        return True
    except Exception as e:
        st.sidebar.error(f"Upload failed: {e}")
        return False


def typewriter(text: str):
    for token in text.split(" "):
        yield token + " "
        time.sleep(0.015)


def now() -> str:
    return datetime.now().strftime("%H:%M")


AVATARS = {"user": ":material/person:", "assistant": ":material/smart_toy:"}

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
          <div style="width:38px;height:38px;border-radius:12px;
                      background:linear-gradient(135deg,#7357e8,#a78bfa);
                      display:flex;align-items:center;justify-content:center;">
            {LOGO_SVG.format(s=20)}
          
        """,
        unsafe_allow_html=True,
    )
    st.caption("Chat with your documents")

    st.toggle(":material/dark_mode: Dark mode", key="dark")
    st.divider()

    st.markdown("**:material/upload_file: Documents**")
    pdf = st.file_uploader("Upload a PDF", type=["pdf"], label_visibility="collapsed")
    if pdf is not None and pdf.name not in st.session_state.ingested_files:
        with st.spinner(f"Ingesting {pdf.name}..."):
            if upload_pdf(pdf):
                st.session_state.ingested_files.append(pdf.name)
                st.toast(f"{pdf.name} is ready", icon=":material/check_circle:")

    for name in st.session_state.ingested_files:
        st.markdown(
            f'<div class="filechip">{FILE_SVG}<span class="n">{name}</span></div>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("**:material/bolt: Quick actions**")
    quick = None
    if st.button("Summarize documents", icon=":material/summarize:", use_container_width=True):
        quick = "Summarize my documents"
    if st.button("Generate 5 Q&A", icon=":material/quiz:", use_container_width=True):
        quick = "Generate 5 questions and answers from my documents"
    if st.button("Extract key dates", icon=":material/event_note:", use_container_width=True):
        quick = "Extract Important Dates from my documents"

    st.divider()
    if st.session_state.messages:
        transcript = "\n\n".join(
            f"[{m['time']}] {m['role'].upper()}: {m['content']}"
            for m in st.session_state.messages
        )
        st.download_button(
            "Export chat",
            transcript,
            file_name="docubot_chat.txt",
            icon=":material/download:",
            use_container_width=True,
        )
    if st.button("New chat", icon=":material/delete_sweep:", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()

inject_css(st.session_state.dark)

# ---------------------------------------------------------------- main
online = backend_online()
st.markdown(
    f"""
    <div class="topbar">
      <div class="mini">{LOGO_SVG.format(s=20)}</div>
      <div>
        <div class="title">DocuBot</div>
        <div class="sub">AI assistant for your PDFs</div>
      </div>
      <div class="pill"><span class="dot {'on' if online else 'off'}"></span>
        {'Online' if online else 'Backend offline'}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

hero = st.empty()

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar=AVATARS[m["role"]]):
        st.markdown(m["content"])
        st.caption(m["time"])

if not st.session_state.messages:
    with hero.container():
        st.markdown(
            f"""
            <div class="hero">
              <div class="logo">{LOGO_SVG.format(s=38)}</div>
              <h1>How can I help you today?</h1>
              <p>Upload a PDF in the sidebar, then ask me anything about it.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("Summarize my documents", icon=":material/summarize:",
                         use_container_width=True, key="h1"):
                quick = "Summarize my documents"
        with c2:
            if st.button("Generate 5 questions & answers", icon=":material/quiz:",
                         use_container_width=True, key="h2"):
                quick = "Generate 5 questions and answers from my documents"
        with c3:
            if st.button("Extract important dates", icon=":material/event_note:",
                         use_container_width=True, key="h3"):
                quick = "Extract Important Dates from my documents"

prompt = st.chat_input("Ask something about your documents...") or quick

if prompt:
    hero.empty()

    st.session_state.messages.append({"role": "user", "content": prompt, "time": now()})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(prompt)
        st.caption(now())

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        with st.spinner("Thinking..."):
            answer = ask_backend(prompt)
        st.write_stream(typewriter(answer))
        st.caption(now())

    st.session_state.messages.append({"role": "assistant", "content": answer, "time": now()})
