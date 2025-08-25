# translator_page.py
import streamlit as st
import json
import re

# --- Load Dictionary from Backend ---
@st.cache_data
def load_creole_dictionary():
    with open("english_kweyol_dictionary.json", "r", encoding="utf-8") as f:
        return json.load(f)

def reverse_dictionary(d):
    return {v: k for k, v in d.items()}

creole_dict = load_creole_dictionary()
english_dict = reverse_dictionary(creole_dict)

# --- Translation Functions ---
def detect_language(text):
    creole_matches = sum(1 for word in re.findall(r"\b\w+\b", text.lower()) if word in english_dict)
    english_matches = sum(1 for word in re.findall(r"\b\w+\b", text.lower()) if word in creole_dict)
    return "creole" if creole_matches > english_matches else "english"

def translate_sentence(text, dictionary):
    tokens = re.findall(r"\b\w+\b|[^\w\s]", text.lower())
    translated_tokens = []
    for token in tokens:
        translated_tokens.append(dictionary.get(token, token) if token.isalpha() else token)

    translated_sentence = ""
    for i, token in enumerate(translated_tokens):
        if i > 0 and re.match(r"\w", token) and re.match(r"\w", translated_tokens[i - 1]):
            translated_sentence += " "
        translated_sentence += token
    return translated_sentence

# --- Streamlit Page Setup ---
st.set_page_config(page_title="English-Kwéyòl Translator", page_icon="🗣️")
st.title("🗣️ English ↔ Kwéyòl Translator")

# --- Input Area (Press Enter to Submit) ---
text_input = st.text_input("Enter a sentence:")
auto_detect = st.toggle("Auto detect language", value=True)
direction = st.radio("Translation direction", ["English ➝ Kwéyòl", "Kwéyòl ➝ English"], disabled=auto_detect)

# --- Translation ---
if text_input:  # Runs immediately on Enter
    if auto_detect:
        lang = detect_language(text_input)
        dictionary = creole_dict if lang == "english" else english_dict
    else:
        dictionary = creole_dict if direction == "English ➝ Kwéyòl" else english_dict

    translated = translate_sentence(text_input, dictionary)
    st.markdown("**Translation:**")
    st.success(translated)
