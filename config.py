import os
from dotenv import load_dotenv

load_dotenv()

def get_secret(key, default=""):
    # Check Streamlit secrets first, then environment variables
    try:
        import streamlit as st
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.getenv(key, default)

GROQ_API_KEY = get_secret("GROQ_API_KEY")
VISION_MODEL = get_secret("VISION_MODEL", "qwen/qwen3.8-27b")
