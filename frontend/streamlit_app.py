
import streamlit as st
import requests
import uuid
import pyttsx3
import tempfile
import os

from streamlit_mic_recorder import speech_to_text


API_URL = "http://127.0.0.1:8000"


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="GoAified Helpdesk",
    page_icon="G",
    layout="centered"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

/* Space for fixed bottom input */
.stMainBlockContainer {
    padding-bottom: 155px;
}

/* Fixed bottom chat input */
.st-key-chat_input_container {
    position: fixed;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    width: min(100%, 850px);
    padding: 12px 20px 22px 20px;
    background-color: var(--background-color);
    z-index: 999;
}

/* Align input controls */
.st-key-chat_input_container [data-testid="stHorizontalBlock"] {
    align-items: flex-end !important;
}

/* Text input height */
.st-key-chat_input_container input {
    min-height: 42px !important;
}

/* Send button height */
.st-key-chat_input_container button {
    min-height: 42px !important;
}

/* Leave microphone iframe at its natural size */

/* Responsive layout */
@media (max-width: 600px) {
    .st-key-chat_input_container {
        width: 100%;
        padding: 10px 10px 20px 10px;
    }

    .stMainBlockContainer {
        padding-bottom: 145px;
    }
}

</style>
""", unsafe_allow_html=True)


# ---------------- PAGE HEADER ----------------

st.title("GoAified Helpdesk")
st.caption("AI-powered HR and IT Assistant")


# ---------------- SESSION INITIALIZATION ----------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I'm your GoAified HR and IT assistant. "
                "How can I help you today?"
            ),
            "sources": [],
            "audio": None
        }
    ]

if "voice_widget_version" not in st.session_state:
    st.session_state.voice_widget_version = 0

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ---------------- TEXT TO SPEECH ----------------

def generate_speech(text):

    audio_path = None
    engine = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as audio_file:
            audio_path = audio_file.name

        engine = pyttsx3.init()
        engine.setProperty("rate", 165)

        engine.save_to_file(text, audio_path)
        engine.runAndWait()

        with open(audio_path, "rb") as file:
            audio_bytes = file.read()

        return audio_bytes

    except Exception as error:
        st.warning(f"Voice generation failed: {error}")
        return None

    finally:
        if engine:
            try:
                engine.stop()
            except Exception:
                pass

        if audio_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except OSError:
                pass


# ---------------- BACKEND STATUS ----------------

try:
    health_response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )

    if health_response.status_code == 200:
        st.success("Assistant is online")
    else:
        st.warning("Backend is not responding correctly.")

except requests.RequestException:
    st.error(
        "Cannot connect to FastAPI. Please start the backend."
    )


st.divider()


# ---------------- VOICE SETTINGS ----------------

speak_responses = st.checkbox(
    "Read assistant responses aloud",
    value=True
)


# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message.get("sources"):
            st.caption(
                "Sources: " + ", ".join(message["sources"])
            )

        # Old audio must not replay on every rerun
        if message.get("audio"):
            st.audio(
                message["audio"],
                format="audio/wav",
                autoplay=False
            )


# ---------------- FIXED BOTTOM CHAT INPUT ----------------

with st.container(key="chat_input_container"):

    st.markdown("**Ask GoAified**")

    col1, col2, col3 = st.columns(
        [7, 1, 1],
        vertical_alignment="bottom"
    )

    with col1:
        typed_question = st.text_input(
            "Message",
            placeholder="Ask an HR or IT question...",
            label_visibility="collapsed",
            key="chat_question"
        )

    with col2:
        voice_text = speech_to_text(
            language="en-IN",
            start_prompt="🎙️",
            stop_prompt="Stop",
            just_once=True,
            use_container_width=True,
            key=f"voice_input_{st.session_state.voice_widget_version}"
        )

    with col3:
        send_clicked = st.button(
            "↑",
            use_container_width=True,
            type="primary"
        )


# ---------------- CAPTURE VOICE QUESTION ----------------

if voice_text and voice_text.strip():

    # Save recognized speech before refreshing the component
    if st.session_state.pending_question is None:

        st.session_state.pending_question = voice_text.strip()

        # Create a fresh microphone component
        st.session_state.voice_widget_version += 1

        # Render the fresh microphone before processing
        st.rerun()


# ---------------- CAPTURE TYPED QUESTION ----------------

if send_clicked and typed_question.strip():

    st.session_state.pending_question = typed_question.strip()


# ---------------- PROCESS QUESTION ----------------

question = st.session_state.pending_question

if question:

    # Clear the text box after submission
    if question == typed_question.strip():
        st.session_state.chat_question = ""

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": question,
                        "session_id": st.session_state.session_id
                    },
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                answer = result.get(
                    "answer",
                    "I couldn't generate a response."
                )

                sources = result.get("sources", [])

                st.write(answer)

                if sources:
                    st.caption(
                        "Sources: " + ", ".join(sources)
                    )

                # ---------------- AUTOMATIC VOICE RESPONSE ----------------

                audio_bytes = None

                if speak_responses:

                    with st.spinner("Generating voice response..."):
                        audio_bytes = generate_speech(answer)

                    if audio_bytes:
                        st.audio(
                            audio_bytes,
                            format="audio/wav",
                            autoplay=True
                        )

                # ---------------- SAVE ASSISTANT RESPONSE ----------------

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "audio": audio_bytes
                })

            except requests.RequestException as error:

                answer = (
                    "Unable to connect to the GoAified backend. "
                    "Please check that the backend is running."
                )

                st.error(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": [],
                    "audio": None
                })

            finally:
                # Clear pending question after processing
                st.session_state.pending_question = None
