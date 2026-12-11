# 🦉 SnapTutor AI

**SnapTutor AI** is a kid-friendly visual homework helper built with **Streamlit** and **Groq's Vision & Safety APIs**. Students aged 8–16 can upload a photo or use their webcam to snap a picture of a math problem, science diagram, or book page and receive clear, step-by-step explanations tailored to their grade level.

---

## ✨ Features

- **📸 Dual Image Input:** Upload existing photos (`PNG`, `JPG`, `WEBP`) or snap a picture directly using your device's webcam.
- **🛡️ 2-Layer Kid-Safety Guard:**
  1. **Instant Keyword Filter:** Regex-based word-boundary check (`\b`) blocks unsafe terms without false positives (e.g., `"skill"` or `"begun"` pass safely).
  2. **AI Safety Classifier:** Uses Groq's `openai/gpt-oss-safeguard-20b` model to verify every question before processing images.
- **🎓 Adaptive Tutoring:**
  - **Age Calibration:** Adjusts vocabulary and depth for Elementary (8–10), Middle School (11–13), or High School (14–16).
  - **Tutor Personalities:** Switch between *Encouraging Mentor*, *Fun Science Coach*, or *Socratic Guide* (gives hints instead of spoiling answers).
- **⚡ Automatic Image Optimization:** Resizes and compresses photos (`max 1024px` JPEG) on the fly for fast API responses.
- **📚 Session Study History:** Keeps track of previous questions, photos, and explanations during your active study session.

---

## 🗂️ Project Structure

```text
snap_tutor/
├── app.py              # Streamlit web interface
├── groq_vision.py      # Core vision, image resizing & 2-layer safety logic
├── config.py           # Environment & Streamlit Secrets loader
├── requirements.txt    # Python dependencies
├── .env                # Local API key (not committed to Git)
└── README.md           # Project documentation
```

---

## 🚀 Quickstart

### 1. Clone the Repository
```bash
git clone https://github.com
cd snap-tutor-ai
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

*(Or install manually: `pip install streamlit openai pillow python-dotenv`)*

### 3. Set Up Your Groq API Key
Get a free API key from the [Groq Console](https://groq.com), then create a `.env` file in the root folder:

```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
VISION_MODEL=qwen/qwen3.8-27b
```

### 4. Run the App
```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

---

## ☁️ Deploying to Streamlit Community Cloud

1. Push your code to a GitHub repository (make sure `.env` is listed in your `.gitignore`).
2. Go to [share.streamlit.io](https://streamlit.io) and connect your repository.
3. Under **Advanced Settings → Secrets**, add your API key:
   ```toml
   GROQ_API_KEY = "gsk_your_actual_groq_api_key_here"
   ```
4. Click **Deploy**!

---

## 🧠 How It Works

```text
[Student Photo + Question]
           │
           ▼
  ┌─────────────────┐
  │ Layer 1: Regex  │──(Blocked Word)──▶ 🚫 Stop & Warn
  └────────┬────────┘
           │ Pass
           ▼
  ┌─────────────────┐
  │ Layer 2: Groq   │──(UNSAFE Verdict)─▶ 🚫 Stop & Warn
  │ Safeguard Model │
  └────────┬────────┘
           │ SAFE
           ▼
  ┌─────────────────┐
  │ Pillow Resize   │ (Max 1024px, Base64 JPEG)
  └────────┬────────┘
           │
           ▼
  ┌─────────────────┐
  │ Groq Vision LLM │──▶ 🦉 Step-by-Step Explanation
  └─────────────────┘
```

---

## 🛠️ Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io)
- **Vision & Safety Inference:** [Groq API](https://groq.com) (`qwen/qwen3.8-27b` & `openai/gpt-oss-safeguard-20b`)
- **Image Processing:** [Pillow (PIL)](https://python-pillow.org)
- **SDK:** OpenAI Python Client (Groq-compatible endpoint)

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
