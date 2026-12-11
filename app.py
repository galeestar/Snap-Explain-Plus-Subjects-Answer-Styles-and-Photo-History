import streamlit as st
from groq_vision import explain_image, get_client, is_safe

# --- Page Config ---
st.set_page_config(
    page_title="SnapTutor AI",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for a friendly, modern look ---
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4ecf7 100%);
    }
    .tutor-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.06);
        border-left: 6px solid #4F46E5;
    }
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
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "history" not in st.session_state:
    st.session_state.history = []
if "prompt_text" not in st.session_state:
    st.session_state.prompt_text = ""

# --- Sidebar: Controls & Personalization ---
with st.sidebar:
    st.title("🦉 SnapTutor Settings")
    st.caption("Powered by Groq Vision & Safety Guard")

    # API Key Check
    if get_client() is None:
        st.error("⚠️ `GROQ_API_KEY` not found! Add it to `.env` or Streamlit Secrets.")
    else:
        st.success("✅ Groq API Connected")

    st.divider()

    # Age / Difficulty Selector
    age_group = st.select_slider(
        "🎓 Student Age Level",
        options=["8–10 (Elementary)", "11–13 (Middle School)", "14–16 (High School)"],
        value="11–13 (Middle School)",
    )

    # Tutor Style Selector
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
    if st.button("🗑️ Clear Study History", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# Build dynamic system prompt based on sidebar choices
SYSTEM_PROMPT = (
    f"You are a friendly tutor for a student aged {age_group}. "
    f"Adopt this persona: {tutor_style}. "
    "Look at the picture and answer the question clearly and step by step. "
    "Use bullet points and bold key terms so it is easy to read. "
    "If the picture or question is not suitable for children, politely say you cannot help with it."
)

# --- Header ---
st.title("📸 SnapTutor AI")
st.markdown("Snap a photo of your **homework, science experiment, or book**, and ask anything!")

# --- Main Two-Column Layout ---
col_input, col_output = st.columns([1, 1.2], gap="large")

with col_input:
    st.subheader("1️⃣ Add Your Photo")
    input_method = st.radio(
        "Choose input method:",
        ["📁 Upload Image", "📷 Take a Photo"],
        horizontal=True,
        label_visibility="collapsed",
    )

    image_bytes = None
    if input_method == "📁 Upload Image":
        uploaded_file = st.file_uploader(
            "Upload PNG, JPG, or WEBP",
            type=["png", "jpg", "jpeg", "webp"],
        )
        if uploaded_file:
            image_bytes = uploaded_file.getvalue()
            st.image(image_bytes, caption="Your Uploaded Photo", use_container_width=True)
    else:
        camera_photo = st.camera_input("Point your camera at your question")
        if camera_photo:
            image_bytes = camera_photo.getvalue()

    st.subheader("2️⃣ Ask a Question")

    # Quick-fill starter chips
    st.caption("Need ideas? Tap a quick prompt:")
    chip_cols = st.columns(3)
    if chip_cols[0].button("🪜 Explain step-by-step", use_container_width=True):
        st.session_state.prompt_text = "Can you explain what is happening here step-by-step?"
    if chip_cols[1].button("🔍 Check my work", use_container_width=True):
        st.session_state.prompt_text = "Can you check my work in this photo and point out any mistakes gently?"
    if chip_cols[2].button("💡 Give me a hint", use_container_width=True):
        st.session_state.prompt_text = "Don't give me the final answer yet—just give me a helpful hint to get started!"

    question = st.text_area(
        "Your question:",
        value=st.session_state.prompt_text,
        placeholder="e.g., How do I solve question #3? or What kind of rock is this?",
        height=100,
    )

    ask_btn = st.button("✨ Ask SnapTutor", type="primary", use_container_width=True)

with col_output:
    st.subheader("3️⃣ Tutor's Explanation")

    if ask_btn:
        if not image_bytes:
            st.warning("📸 Please upload or snap a photo first!")
        elif not question.strip():
            st.warning("✏️ Please type a question or click one of the quick prompts!")
        else:
            # Step 1: Safety Check
            with st.status("🛡️ Checking safety & reading image...", expanded=True) as status:
                st.write("Running 2-layer kid-safety check...")
                safe, reason = is_safe(question)

                if not safe:
                    status.update(label="🚫 Question Blocked", state="error", expanded=False)
                    st.error(f"I can't answer that question because **{reason}**. Try asking something else about your schoolwork!")
                    st.stop()

                st.write(f"✅ Safety passed ({reason}). Analyzing photo with Groq Vision...")
                answer, error = explain_image(
                    image_bytes=image_bytes,
                    question=question,
                    tutor=SYSTEM_PROMPT,
                    max_tokens=max_tokens,
                )

                if error:
                    status.update(label="⚠️ Something went wrong", state="error", expanded=False)
                    st.error(error)
                else:
                    status.update(label="🎉 Ready!", state="complete", expanded=False)
                    # Save to session history
                    st.session_state.history.insert(0, {
                        "question": question,
                        "answer": answer,
                        "image": image_bytes,
                        "style": tutor_style,
                    })

    # Display latest result or empty state
    if st.session_state.history:
        latest = st.session_state.history[0]
        st.markdown('<div class="safety-badge">🛡️ Kid-Safe Verified</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="tutor-card">{latest["answer"]}</div>', unsafe_allow_html=True)

        # Follow-up tip
        st.info("💬 **Still stuck?** Change the Tutor Personality to *Socratic Guide* or ask a follow-up question on the left!")
    else:
        st.info("👈 Upload a picture of a math problem, diagram, or page from a book to get started!")

# --- Study History Gallery ---
if len(st.session_state.history) > 1:
    st.divider()
    st.subheader("📚 Earlier in This Study Session")
    for idx, item in enumerate(st.session_state.history[1:], start=1):
        with st.expander(f"Q{idx}: {item['question'][:70]}..."):
            h_col1, h_col2 = st.columns([1, 3])
            with h_col1:
                st.image(item["image"], use_container_width=True)
            with h_col2:
                st.caption(f"Mode: {item['style']}")
                st.markdown(item["answer"])
