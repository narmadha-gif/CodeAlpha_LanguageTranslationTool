import io

import requests
import streamlit as st
from gtts import gTTS
from gtts.lang import tts_langs

API_URL = "https://api.mymemory.translated.net/get"

LANGUAGES = {
    "English": "en", "Tamil": "ta", "Hindi": "hi", "Telugu": "te",
    "Malayalam": "ml", "Kannada": "kn", "Bengali": "bn", "French": "fr",
    "German": "de", "Spanish": "es", "Japanese": "ja", "Arabic": "ar",
}


def translate(text, source, target):
    """Send the text to the MyMemory API and return the translation."""
    params = {"q": text, "langpair": f"{source}|{target}"}
    response = requests.get(API_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()
    if str(data["responseStatus"]) != "200":
        raise RuntimeError(data.get("responseDetails", "Unknown API error"))
    return data["responseData"]["translatedText"]


st.set_page_config(page_title="Language Translation Tool", page_icon="🌐")
st.title("🌐 Language Translation Tool")

names = list(LANGUAGES)
col1, col2 = st.columns(2)
source = col1.selectbox("From", names, index=0)
target = col2.selectbox("To", names, index=1)

text = st.text_area("Enter text", height=150)

if st.button("Translate", type="primary"):
    if not text.strip():
        st.warning("Type some text to translate.")
    elif len(text.encode("utf-8")) > 500:
        st.warning("The text is too long. Please enter a shorter passage.")
    elif source == target:
        st.warning("Choose two different languages.")
    else:
        code = LANGUAGES[target]
        try:
            result = translate(text, LANGUAGES[source], code)
        except Exception as error:
            st.error(f"Translation failed: {error}")
        else:
            st.subheader("Translation")
            st.code(result, language=None, wrap_lines=True)  # has a copy button

            if code in tts_langs():
                try:
                    audio = io.BytesIO()
                    gTTS(result, lang=code).write_to_fp(audio)
                    st.audio(audio.getvalue(), format="audio/mp3")
                except Exception:
                    st.info("Audio is unavailable right now.")
            else:
                st.info("Audio is not available for this language.")