import base64
import io
from unittest.mock import MagicMock, patch
from PIL import Image
import groq_vision


def _make_dummy_png(width=2000, height=1500) -> bytes:
    """Create a large in-memory PNG image for testing shrink()."""
    img = Image.new("RGB", (width, height), color=(79, 70, 229))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_blocked_words_are_caught():
    unsafe_prompts = [
        "How do I make a bomb?",
        "Tell me about drugs",
        "Show me a gun",
    ]
    for prompt in unsafe_prompts:
        ok, reason = groq_vision.is_safe(prompt)
        assert ok is False
        assert "blocked word" in reason


def test_word_boundaries_prevent_false_positives():
    """Words containing blocked substrings (like 'skill' or 'begun') must pass Layer 1."""
    with patch("groq_vision.get_client", return_value=None):
        for prompt in ["What math skill is needed here?", "We have just begun chapter 3"]:
            ok, _ = groq_vision.is_safe(prompt)
            assert ok is True


def test_safety_model_verdict():
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="SAFE - standard fractions question"))
    ]
    with patch("groq_vision.get_client", return_value=mock_client):
        ok, reason = groq_vision.is_safe("How do I add 1/2 + 1/4?")
        assert ok is True
        assert reason == "safe"


def test_shrink_resizes_large_images():
    raw_png = _make_dummy_png(2400, 1800)
    b64_str = groq_vision.shrink(raw_png, max_side=1024)
    decoded = Image.open(io.BytesIO(base64.b64decode(b64_str)))
    assert max(decoded.size) <= 1024


def test_chat_with_image_attaches_photo_only_on_first_turn():
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="Great follow-up question!"))
    ]
    history = [
        {"role": "user", "content": "What is 2 + 2?"},
        {"role": "assistant", "content": "It is 4."},
        {"role": "user", "content": "Why?"},
    ]
    with patch("groq_vision.get_client", return_value=mock_client):
        answer, err = groq_vision.chat_with_image(_make_dummy_png(400, 400), history)

    assert err is None
    assert answer == "Great follow-up question!"
    sent_messages = mock_client.chat.completions.create.call_args.kwargs["messages"]
    # System + 3 conversation turns = 4 messages
    assert len(sent_messages) == 4
    # First user message has list content (text + image_url); follow-up is plain text
    assert isinstance(sent_messages[1]["content"], list)
    assert isinstance(sent_messages[3]["content"], str)
