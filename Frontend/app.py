import html
import os

import requests
import streamlit as st


API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://assistant-3-mtuc.onrender.com"
).rstrip("/")
REQUEST_TIMEOUT = 300


def api_error(response):
    """Return a readable error message from a FastAPI response."""
    try:
        body = response.json()
    except ValueError:
        return f"Backend error (HTTP {response.status_code})."

    if isinstance(body, dict):
        detail = body.get("detail") or body.get("message")
        if isinstance(detail, str):
            return detail
    return f"Backend error (HTTP {response.status_code})."


def process_video(url):
    response = requests.post(
        f"{API_BASE_URL}/process-url",
        json={"url": url},
        timeout=REQUEST_TIMEOUT,
    )
    if not response.ok:
        raise RuntimeError(api_error(response))

    try:
        result = response.json()
    except ValueError as exc:
        raise RuntimeError("The backend returned an invalid response.") from exc

    if not isinstance(result, dict) or not result.get("message"):
        raise RuntimeError("The backend response did not include a success message.")
    return result


def ask_backend(question):
    response = requests.post(
        f"{API_BASE_URL}/ask",
        json={"question": question},
        timeout=REQUEST_TIMEOUT,
    )
    if not response.ok:
        raise RuntimeError(api_error(response))

    try:
        result = response.json()
    except ValueError as exc:
        raise RuntimeError("The backend returned an invalid response.") from exc

    answer = result.get("answer") if isinstance(result, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("The backend response did not include an answer.")
    return answer.strip()


def show_connection_error(error):
    if isinstance(error, requests.exceptions.ConnectionError):
        st.error(
            f"Could not connect to {API_BASE_URL}. Start the FastAPI backend and try again."
        )
    elif isinstance(error, requests.exceptions.Timeout):
        st.error("The request took too long. Please try again.")
    elif isinstance(error, requests.exceptions.RequestException):
        st.error(f"Could not reach the backend: {error}")
    else:
        st.error(str(error))


def inject_styles():
    """Apply the dark, responsive chat interface styles."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

        :root {
            --page: #090a12;
            --ink: #f5f4fb;
            --muted: #a4a2b5;
            --line: rgba(167, 158, 255, 0.16);
        }
        .stApp {
            color: var(--ink);
            background:
                radial-gradient(ellipse at 10% 0%, rgba(86, 56, 167, 0.2), transparent 34%),
                radial-gradient(ellipse at 90% 15%, rgba(36, 104, 173, 0.14), transparent 31%),
                var(--page);
            font-family: 'DM Sans', sans-serif;
        }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stMainBlockContainer"] {
            max-width: 760px;
            padding: 1.2rem 1rem 5rem;
        }
        [data-testid="stBottom"],
        [data-testid="stBottomBlockContainer"] {
            background: rgba(9, 10, 18, 0.96) !important;
            border-top: 0 !important;
            box-shadow: none !important;
        }
        [data-testid="stBottomBlockContainer"] {
            padding: 0.55rem 1rem 0.9rem !important;
        }
        h1, h2, h3 { color: var(--ink) !important; font-family: 'Space Grotesk', sans-serif !important; }
        .top-brand {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            padding-top: 0.25rem;
            color: #f0eef9;
            font: 600 1rem 'Space Grotesk', sans-serif;
        }
        .youtube-mark {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 2rem;
            height: 1.42rem;
            border-radius: 0.45rem;
            background: #ff0033;
            color: white;
            font-size: 0.78rem;
            line-height: 1;
            box-shadow: 0 4px 16px rgba(255, 0, 51, 0.22);
        }
        div.stButton > button {
            min-height: 2.25rem;
            padding: 0.2rem 0.65rem;
            border: 1px solid var(--line);
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.045);
            color: #dedbea;
            font-size: 0.82rem;
            font-weight: 600;
            white-space: nowrap;
            transition: background 140ms ease, border-color 140ms ease;
        }
        div.stButton > button:hover {
            border-color: rgba(167, 139, 250, 0.38);
            background: rgba(167, 139, 250, 0.12);
            color: white;
        }
        .success-banner {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            margin: 0.8rem 0 0.35rem;
            padding: 0.35rem 0.7rem;
            border: 1px solid rgba(89, 190, 145, 0.2);
            border-radius: 999px;
            background: rgba(36, 118, 83, 0.12);
            color: #a4e2c2;
            font-size: 0.78rem;
        }
        .video-pill {
            display: inline-block;
            max-width: 100%;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-bottom: 0.6rem;
            padding: 0.4rem 0.75rem;
            border: 1px solid var(--line);
            border-radius: 999px;
            background: rgba(20, 21, 39, 0.68);
            color: #cfcae2;
            font-size: 0.78rem;
        }
        .welcome-title {
            margin-top: clamp(4.5rem, 15vh, 9rem);
            text-align: center;
            animation: fade-up 240ms ease-out both;
        }
        .welcome-title h1 {
            margin: 0 0 0.55rem;
            font-size: clamp(1.8rem, 5vw, 2.35rem);
            letter-spacing: -0.04em;
        }
        .welcome-title p { margin: 0; color: var(--muted); font-size: 0.96rem; }
        @keyframes fade-up {
            from { opacity: 0; transform: translateY(7px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .welcome-disclaimer {
            margin-top: 0.85rem;
            color: #79788b;
            text-align: center;
            font-size: 0.74rem;
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]) {
            max-width: 760px;
            margin: 1.35rem auto 0;
            padding: 0.48rem 0.55rem 0.48rem 1rem;
            border: 1px solid rgba(255, 255, 255, 0.13);
            border-radius: 28px;
            background: rgba(26, 27, 35, 0.94);
            box-shadow: 0 10px 32px rgba(0, 0, 0, 0.25);
            transition: border-color 150ms ease, box-shadow 150ms ease;
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]):focus-within {
            border-color: rgba(167, 139, 250, 0.62);
            box-shadow: 0 0 0 2px rgba(167, 139, 250, 0.14), 0 10px 32px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]) [data-testid="stVerticalBlock"] {
            gap: 0;
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]) [data-testid="stHorizontalBlock"] {
            align-items: center;
            gap: 0.5rem;
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]) [data-testid="stTextInput"] input {
            min-height: 2.55rem;
            padding: 0.4rem 0.15rem;
            border: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
            font-size: 0.98rem;
        }
        div[data-testid="stForm"]:has(input[placeholder="Ask anything about this video"]) div.stButton > button {
            width: 2.55rem;
            min-width: 2.55rem;
            height: 2.55rem;
            min-height: 2.55rem;
            padding: 0;
            border: 0;
            border-radius: 50%;
            background: linear-gradient(135deg, #a78bfa, #6585ee);
            color: #fff;
            font-size: 1.2rem;
        }
        [data-testid="stChatMessage"] {
            border: 1px solid rgba(167, 158, 255, 0.11);
            border-radius: 16px;
            background: rgba(20, 21, 39, 0.72);
        }
        .user-bubble {
            width: fit-content;
            max-width: 88%;
            margin: 0 0 0 auto;
            padding: 0.7rem 1rem;
            border: 1px solid rgba(105, 163, 238, 0.12);
            border-radius: 22px;
            background: #173d6d;
            color: #f5f7fc;
            line-height: 1.55;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }
        .assistant-mark {
            display: flex;
            align-items: flex-start;
            justify-content: center;
            width: 1.7rem;
            height: 1.7rem;
            padding-top: 0.1rem;
            border-radius: 50%;
            background: rgba(167, 139, 250, 0.15);
            color: #c6b5ff;
            font-size: 0.9rem;
        }
        div[data-testid="stChatInput"] {
            width: min(760px, calc(100vw - 2rem)) !important;
            max-width: 760px !important;
            margin: 0 auto !important;
            padding: 0.42rem 0.5rem 0.42rem 0.9rem !important;
            border: 1px solid rgba(255, 255, 255, 0.13) !important;
            border-radius: 28px !important;
            background: rgba(26, 27, 35, 0.94) !important;
            box-shadow: 0 10px 32px rgba(0, 0, 0, 0.25) !important;
            transition: border-color 150ms ease, box-shadow 150ms ease;
        }
        div[data-testid="stChatInput"]:focus-within {
            border-color: rgba(167, 139, 250, 0.62) !important;
            box-shadow: 0 0 0 2px rgba(167, 139, 250, 0.14), 0 10px 32px rgba(0, 0, 0, 0.25) !important;
        }
        div[data-testid="stChatInput"] textarea {
            min-height: 2.55rem;
            border: 0 !important;
            border-radius: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
            padding: 0.5rem 0.15rem !important;
        }
        div[data-testid="stChatInput"] button {
            width: 2.55rem !important;
            min-width: 2.55rem !important;
            height: 2.55rem !important;
            border: 0 !important;
            border-radius: 50% !important;
            background: linear-gradient(135deg, #a78bfa, #6585ee) !important;
            color: #fff !important;
            box-shadow: none !important;
        }
        div[data-testid="stChatInput"] button:disabled {
            background: rgba(167, 139, 250, 0.45) !important;
            color: rgba(255, 255, 255, 0.8) !important;
        }
        .setup-title {
            padding: 1.2rem 0 1.6rem;
            text-align: center;
        }
        .setup-title h1 { font-size: clamp(2rem, 6vw, 3.2rem); letter-spacing: -0.05em; }
        .setup-title p { color: var(--muted); }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--line);
            border-radius: 20px;
            background: rgba(20, 21, 39, 0.7);
        }
        .quiet-note { color: #858397; text-align: center; font-size: 0.78rem; }
        @media (max-width: 600px) {
            [data-testid="stMainBlockContainer"] { padding: 0.8rem 0.8rem 4rem; }
            [data-testid="stBottomBlockContainer"] { padding: 0.5rem 0.65rem 0.75rem !important; }
            .top-brand { font-size: 0.86rem; gap: 0.45rem; }
            .youtube-mark { width: 1.7rem; height: 1.25rem; }
            div.stButton > button { padding: 0.15rem 0.45rem; font-size: 0.76rem; }
            .welcome-title { margin-top: 12vh; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def send_question(question):
    """Store a user turn and request its answer from the existing backend."""
    question = question.strip()
    if not question:
        return

    st.session_state.messages.append({"role": "user", "content": question})
    try:
        with st.spinner("Thinking..."):
            answer = ask_backend(question)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()
    except (requests.exceptions.RequestException, RuntimeError) as error:
        show_connection_error(error)


def clear_chat():
    """Reset the conversation while keeping its processed video active."""
    st.session_state.messages = []


def start_new_video():
    """Reset video and chat state so a different video can be processed."""
    st.session_state.video_processed = False
    st.session_state.video_url = ""
    st.session_state.video_id = ""
    st.session_state.processing_message = ""
    st.session_state.messages = []
    st.session_state.video_url_input = ""


def render_active_chat():
    """Show the active video's header and either the welcome or chat state."""
    title_col, clear_col, new_col = st.columns([3.5, 1, 1])
    with title_col:
        st.markdown(
            '<div class="top-brand"><span class="youtube-mark">▶</span>'
            '<span>YouTube AI Assistant</span></div>',
            unsafe_allow_html=True,
        )
    with clear_col:
        st.button(
            "Clear chat",
            key="clear_chat",
            on_click=clear_chat,
            use_container_width=True,
        )
    with new_col:
        st.button(
            "New video",
            key="new_video",
            on_click=start_new_video,
            use_container_width=True,
        )

    success_message = html.escape(st.session_state.processing_message)
    st.markdown(
        f'<div class="success-banner">✓ &nbsp; {success_message}</div>',
        unsafe_allow_html=True,
    )
    video_details = html.escape(st.session_state.video_url)
    if st.session_state.video_id:
        video_details += f"  ·  ID: {html.escape(st.session_state.video_id)}"
    st.markdown(
        f'<div class="video-pill">▶ &nbsp; {video_details}</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.messages:
        st.markdown(
            '<div class="welcome-title"><h1>Where should we begin?</h1>'
            '<p>Ask anything about this video, from a quick summary to a specific detail.</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("welcome_chat_form", clear_on_submit=True):
            input_col, send_col = st.columns([12, 1])
            with input_col:
                question = st.text_input(
                    "Your message",
                    placeholder="Ask anything about this video",
                    label_visibility="collapsed",
                )
            with send_col:
                submitted = st.form_submit_button("↑", help="Send message")
        if submitted and question.strip():
            send_question(question)
        st.markdown(
            '<div class="welcome-disclaimer">Answers are generated from the processed video transcript.</div>',
            unsafe_allow_html=True,
        )
        return

    for message in st.session_state.messages:
        if message["role"] == "user":
            _, user_col = st.columns([1, 3.5])
            with user_col:
                st.markdown(
                    f'<div class="user-bubble">{html.escape(message["content"])}</div>',
                    unsafe_allow_html=True,
                )
        else:
            assistant_col, _ = st.columns([3.5, 1])
            with assistant_col:
                icon_col, response_col = st.columns([0.38, 5])
                with icon_col:
                    st.markdown(
                        '<div class="assistant-mark">✦</div>',
                        unsafe_allow_html=True,
                    )
                with response_col:
                    st.markdown(message["content"])

    question = st.chat_input("Ask anything about this video...")
    if question and question.strip():
        send_question(question)


def render_setup():
    """Show the simple video setup page before the first conversation."""
    st.markdown(
        '<div class="setup-title"><div class="youtube-mark">▶</div>'
        '<h1>YouTube AI Assistant</h1>'
        '<p>Chat with a YouTube video using its transcript.</p></div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.subheader("Add a video")
        st.caption("Paste a YouTube link to process its transcript.")
        with st.form("video_form"):
            video_url = st.text_input(
                "YouTube video URL",
                placeholder="https://www.youtube.com/watch?v=...",
                key="video_url_input",
            )
            process_clicked = st.form_submit_button("Process Video", use_container_width=True)

    if process_clicked:
        if not video_url.strip():
            st.warning("Enter a YouTube video URL.")
        else:
            # The backend resets its active retriever when a processing request begins.
            st.session_state.video_processed = False
            try:
                with st.spinner("Processing video transcript..."):
                    result = process_video(video_url.strip())
                st.session_state.video_processed = True
                st.session_state.video_url = video_url.strip()
                st.session_state.video_id = result.get("video_id", "")
                st.session_state.processing_message = result["message"]
                st.session_state.messages = []
                st.rerun()
            except (requests.exceptions.RequestException, RuntimeError) as error:
                show_connection_error(error)
    st.markdown(
        '<div class="quiet-note">Answers are grounded in the video transcript.</div>',
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="YouTube AI Assistant",
        page_icon="▶️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_styles()

    st.session_state.setdefault("video_processed", False)
    st.session_state.setdefault("video_url", "")
    st.session_state.setdefault("video_url_input", st.session_state.video_url)
    st.session_state.setdefault("video_id", "")
    st.session_state.setdefault("processing_message", "Video processed successfully")
    st.session_state.setdefault("messages", [])

    if st.session_state.video_processed:
        render_active_chat()
    else:
        render_setup()


if __name__ == "__main__":
    main()
