import streamlit as st
from groq_vision import chat_with_image, get_client, is_safe

# --- Page Config ---
st.set_page_config(
    page_title="SnapTutor AI",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS ---
st.markdown(
    """
    <style>
        .safety-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            background-color: #DCFCE7;
            color: #166534;
            margin-bottom: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State Initialization ---
if "active_image" not in st.session_state:
    st.session_state.active_image = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history" not in st.session_state:
    st.session_state.history = []
if "prompt_text" not in st.session_state:
    st.session_state.prompt_text = ""

# --- Sidebar: Controls & Personalization ---
with st.sidebar:
    st.title("🦉 SnapTutor Settings")
    st.caption("Powered by Groq Vision & Safety Guard")

    if get_client() is None:
        st.error("⚠️ `GROQ_API_KEY` not found! Add it to `.env` or Streamlit Secrets.")
    else:
        st.success("✅ Groq API Connected")

    st.divider()

    age_group = st.select_slider(
        "🎓 Student Age Level",
        options=["8–10 (Elementary)", "11–13 (Middle School)", "14–16 (High School)"],
        value="11–13 (Middle School)",
    )

    tutor_style = st.radio(
        "🎭 Tutor Personality",
        [
            "🦉 Encouraging Mentor (Step-by-step)",
            "🚀 Fun Science Coach (Analogies & emojis)",
            "🧩 Socratic Guide (Gives hints, not just answers)",
        ],
    )

    max_tokens = st.slider("📏 Explanation Length", 300, 1200, 700, step=100)

    st.divider()
    if st.button("🗑️ Start New Topic / Clear Chat", use_container_width=True):
        if st.session_state.messages and st.session_state.active_image:
            st.session_state.history.insert(
                0,
                {
                    "image": st.session_state.active_image,
                    "messages": st.session_state.messages.copy(),
                    "style": tutor_style,
                },
            )
        st.session_state.messages = []
        st.session_state.prompt_text = ""
        st.rerun()

SYSTEM_PROMPT = (
    f"You are a friendly tutor for a student aged {age_group}. "
    f"Adopt this persona: {tutor_style}. "
    "Look at the picture and answer the student's questions clearly and step by step. "
    "Remember earlier parts of the conversation so follow-up questions make sense. "
    "Use bullet points and bold key terms so it is easy to read. "
    "If the picture or question is not suitable for children, politely say you cannot help with it."
)


def handle_question(user_question: str):
    if not st.session_state.active_image:
        st.warning("📸 Please upload or snap a photo first!")
        return
    if not user_question or not user_question.strip():
        return

    with st.status("🛡️ Checking safety & thinking...", expanded=False) as status:
        safe, reason = is_safe(user_question)
        if not safe:
            status.update(label="🚫 Question Blocked", state="error")
            st.error(
                f"I can't answer that question because **{reason}**. "
                "Try asking something else about your schoolwork!"
            )
            return

        st.session_state.messages.append({"role": "user", "content": user_question})

        answer, error = chat_with_image(
            image_bytes=st.session_state.active_image,
            chat_history=st.session_state.messages,
            tutor=SYSTEM_PROMPT,
            max_tokens=max_tokens,
        )

        if error:
            st.session_state.messages.pop()
            status.update(label="⚠️ Something went wrong", state="error")
            st.error(error)
        else:
            st.session_state.messages.append({"role": "assistant", "content": answer})
            status.update(label="🎉 Ready!", state="complete")


# --- Header ---
st.title("📸 SnapTutor AI")
st.markdown(
    "Snap a photo of your **homework, science experiment, or book**, and chat with your AI tutor!"
)

# --- Main Two-Column Layout ---
col_input, col_output = st.columns([1, 1.3], gap="large")

with col_input:
    st.subheader("1️⃣ Your Photo")
    input_method = st.radio(
        "Choose input method:",
        ["📁 Upload Image", "📷 Take a Photo"],
        horizontal=True,
        label_visibility="collapsed",
    )

    new_image_bytes = None
    if input_method == "📁 Upload Image":
        uploaded_file = st.file_uploader(
            "Upload PNG, JPG, or WEBP",
            type=["png", "jpg", "jpeg", "webp"],
        )
        if uploaded_file is not None:
            new_image_bytes = uploaded_file.getvalue()
    else:
        camera_photo = st.camera_input("Point your camera at your question")
        if camera_photo is not None:
            new_image_bytes = camera_photo.getvalue()

    if new_image_bytes and new_image_bytes != st.session_state.active_image:
        if st.session_state.messages and st.session_state.active_image:
            st.session_state.history.insert(
                0,
                {
                    "image": st.session_state.active_image,
                    "messages": st.session_state.messages.copy(),
                    "style": tutor_style,
                },
            )
        st.session_state.active_image = new_image_bytes
        st.session_state.messages = []

    if st.session_state.active_image:
        st.image(
            st.session_state.active_image,
            caption="Active Study Photo",
            use_container_width=True,
        )

    if not st.session_state.messages:
        st.subheader("2️⃣ Start With a Question")
        chip_cols = st.columns(3)
        if chip_cols[0].button("🪜 Explain step-by-step", use_container_width=True):
            st.session_state.prompt_text = (
                "Can you explain what is happening here step-by-step?"
            )
        if chip_cols[1].button("🔍 Check my work", use_container_width=True):
            st.session_state.prompt_text = (
                "Can you check my work in this photo and point out any mistakes gently?"
            )
        if chip_cols[2].button("💡 Give me a hint", use_container_width=True):
            st.session_state.prompt_text = (
                "Don't give me the final answer yet—just give me a helpful hint to get started!"
            )

        first_question = st.text_area(
            "Your question:",
            value=st.session_state.prompt_text,
            placeholder="e.g., How do I solve question #3? or What kind of rock is this?",
            height=90,
        )
        if st.button("✨ Ask SnapTutor", type="primary", use_container_width=True):
            handle_question(first_question)
            st.rerun()

with col_output:
    st.subheader("💬 Tutor Chat")

    if not st.session_state.messages:
        st.info(
            "👈 Upload a picture on the left and ask your first question to start chatting!"
        )
    else:
        st.markdown(
            '<div class="safety-badge">🛡️ Kid-Safe Conversation Active</div>',
            unsafe_allow_html=True,
        )

        chat_container = st.container(height=480)
        with chat_container:
            for msg in st.session_state.messages:
                avatar = "🧑‍🎓" if msg["role"] == "user" else "🦉"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

        st.caption("Quick follow-ups:")
        f_cols = st.columns(3)
        if f_cols[0].button("🧸 Explain it simpler", use_container_width=True):
            handle_question(
                "Can you explain that again in simpler words with an everyday example?"
            )
            st.rerun()
        if f_cols[1].button("🎯 Quiz me on this!", use_container_width=True):
            handle_question(
                "Give me 1 short practice question like this so I can test myself. Wait for my answer!"
            )
            st.rerun()
        if f_cols[2].button("❓ Why does that work?", use_container_width=True):
            handle_question("Why does that rule or method work here?")
            st.rerun()

        follow_up = st.chat_input("Ask a follow-up question about this photo...")
        if follow_up:
            handle_question(follow_up)
            st.rerun()

# --- Archived Study Sessions ---
if st.session_state.history:
    st.divider()
    st.subheader("📚 Earlier Study Sessions")
    for idx, session in enumerate(st.session_state.history, start=1):
        first_q = session["messages"][0]["content"]
        with st.expander(f"Session {idx}: {first_q[:70]}..."):
            h_col1, h_col2 = st.columns([1, 3])
            with h_col1:
                st.image(session["image"], use_container_width=True)
            with h_col2:
                st.caption(
                    f"Mode: {session['style']} • {len(session['messages']) // 2} Q&As"
                )
                for m in session["messages"]:
                    speaker = (
                        "**Student:**" if m["role"] == "user" else "**🦉 SnapTutor:**"
                    )
                    st.markdown(f"{speaker} {m['content']}")
