# app_streamlit.py
import streamlit as st
import os
import threading
import time
from datetime import datetime

# Твои модули
from recorder import AudioRecorder
from transcriber import FasterWhisperTranscriber
from translator import translate_text
from tts import tts_sync
from utils import convert_to_wav

# === Настройки ===
RECORDED_FILE = "output/temp_recording.wav"
OUTPUT_TTS_FILE = "output/output_speech.mp3"
OUTPUT_TXT_FILE = "output/temp_translation.txt"
INPUT_TTS_FILE = "input/temp_input.wav"
UPLOADED_AUDIO = "input/uploaded_audio.wav"

# Языки
TRANSCRIPTION_LANGUAGES = {
    "Русский": "ru",
    "Английский": "en",
    "Немецкий": "de",
    "Французский": "fr",
    "Испанский": "es",
    "Китайский": "zh-CN",
}

TTS_VOICES = {
    #"Английский": "en-US-JennyNeural",
    #"Русский": "ru-RU-SvetlanaNeural",
    "Английский": "en-US-ChristopherNeural",
    "Русский": "ru-RU-DmitryNeural",
    "Немецкий": "de-DE-KatjaNeural",
    "Французский": "fr-FR-DeniseNeural",
    "Испанский": "es-ES-ElviraNeural",
    "Китайский": "zh-CN-XiaoxiaoNeural",
}

# === Загрузка модели при старте ===
@st.cache_resource
def load_transcriber():
    model_dir = "models/models--Systran--faster-whisper-small/snapshots/536b0662742c02347bc0e980a01041f333bce120/"    #model.bin"
    if not os.path.exists(model_dir):
        st.error(f"❌ Папка модели не найдена: {model_dir}")
        st.info("Убедитесь, что папка 'models/models--Systran--faster-whisper-small/snapshots/536b0662742c02347bc0e980a01041f333bce120/' содержит файлы модели.")
        st.stop()
    if not os.path.exists(os.path.join(model_dir, "model.bin")):
        st.error("❌ Не найден файл 'model.bin' в папке модели.")
        st.stop()

    try:
        return FasterWhisperTranscriber(model_path=model_dir)
    except Exception as e:
        st.error(f"❌ Не удалось загрузить модель: {e}")
        st.exception(e)
        st.stop()

# === UI ===
st.set_page_config(page_title="🎙️ Speech-to-Speech Translator", layout="centered")
st.title("🎙️ Speech-to-Speech Translator")
st.markdown("Записывайте речь или загружайте аудио — получайте перевод и озвучку!")

# Инициализация
transcriber = load_transcriber()
if transcriber is None:
    st.stop()

# Состояния
if 'recorder' not in st.session_state:
    st.session_state.recorder = None
if 'is_recording' not in st.session_state:
    st.session_state.is_recording = False
if 'transcript' not in st.session_state:
    st.session_state.transcript = ""
if 'translation' not in st.session_state:
    st.session_state.translation = ""

# === Вкладки ===
tab1, tab2 = st.tabs(["🎤 Микрофон", "📁 Файл"])

# --- Вкладка 1: Микрофон ---
with tab1:
    st.subheader("Запись с микрофона")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🟢 Начать запись", disabled=st.session_state.is_recording):
            st.session_state.is_recording = True
            st.session_state.recorder = AudioRecorder(RECORDED_FILE)
            st.session_state.recorder.start_recording()
            st.rerun()

    with col2:
        if st.button("🔴 Остановить запись", disabled=not st.session_state.is_recording):
            st.session_state.is_recording = False
            if st.session_state.recorder:
                st.session_state.recorder.stop_recording()
            st.rerun()

    if st.session_state.is_recording:
        st.warning("🎤 Идёт запись... Нажмите 'Остановить'")

# --- Вкладка 2: Файл ---
with tab2:
    st.subheader("Загрузите аудиофайл")
    uploaded_file = st.file_uploader("Выберите файл", type=["wav", "mp3", "m4a", "ogg", "flac"])
    if uploaded_file:
        # Сохраняем загруженный файл
        with open(UPLOADED_AUDIO, "wb") as f:
            f.write(uploaded_file.read())
        st.audio(UPLOADED_AUDIO)
        st.session_state.uploaded_file = UPLOADED_AUDIO

# === Выбор языков ===
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    transcribe_lang = st.selectbox("Язык оригинала", list(TRANSCRIPTION_LANGUAGES.keys()), index=0)
with col2:
    target_lang = st.selectbox("Язык перевода", list(TTS_VOICES.keys()), index=0)

# === Кнопка перевода ===
if st.button("🚀 Перевести и озвучить", type="primary"):
    # Определяем источник аудио
    audio_path = None
    if not st.session_state.is_recording and os.path.exists(RECORDED_FILE):
        audio_path = RECORDED_FILE
    elif hasattr(st.session_state, 'uploaded_file') and os.path.exists(st.session_state.uploaded_file):
        audio_path = st.session_state.uploaded_file

    if not audio_path:
        st.error("❌ Не выбрано аудио. Запишите или загрузите файл.")
    else:
        status = st.empty()
        status.info("Конвертация аудио...")
        time.sleep(0.5)

        try:
            # Конвертация
            wav_path = convert_to_wav(audio_path, INPUT_TTS_FILE)
            status.info("Распознавание речи...")
            time.sleep(0.5)

            # Транскрибация
            lang_code = TRANSCRIPTION_LANGUAGES[transcribe_lang]
            transcript = transcriber.transcribe_file(wav_path, language=lang_code)
            st.session_state.transcript = transcript
            status.info("Перевод...")
            time.sleep(0.5)

            # Перевод
            target_lang_code = TRANSCRIPTION_LANGUAGES[target_lang]
            translated = translate_text(transcript, source_lang="auto", target_lang=target_lang_code)
            st.session_state.translation = translated
            status.info("Озвучка...")
            time.sleep(0.5)

            # TTS
            tts_voice = TTS_VOICES[target_lang]
            tts_sync(translated, OUTPUT_TTS_FILE, voice=tts_voice)

            # Сохранение
            #with open(f"translation_{int(time.time())}.txt", "w", encoding="utf-8") as f:
            with open(OUTPUT_TXT_FILE, "w", encoding="utf-8") as f:
                timestamp = datetime.now().strftime('%d.%m.%Y_%H:%M:%S')
                f.write(f"Дата: {timestamp}\n")
                f.write(f"Текст:\n{transcript}\n\n")
                f.write(f"Перевод:\n{translated}\n")

            status.success("✅ Готово!")
            st.balloons()

        except Exception as e:
            st.error(f"❌ Ошибка: {e}")

# === Вывод результатов ===
if st.session_state.transcript:
    st.markdown("### 📝 Транскрипция")
    st.text_area("", st.session_state.transcript, height=100)

if st.session_state.translation:
    st.markdown("### 🌐 Перевод")
    st.text_area("", st.session_state.translation, height=100)
    #st.audio(OUTPUT_TTS_FILE)                  # включение озвучки вручную
    st.audio(OUTPUT_TTS_FILE, autoplay=True)   # включение озвучки автоматически
    
    # === Кнопки скачивания: рядом в одной строке ===
    col_download1, col_download2 = st.columns(2)
    # Кнопка: Скачать текст
    with col_download1:
        try:
            with open(OUTPUT_TXT_FILE, "r", encoding="utf-8") as f:
                st.download_button(
                    label="📄 Скачать текст перевода (.txt)",
                    data=f,
                    file_name=f"translation text - {datetime.now().strftime('%d.%m.%Y %H.%M.%S')}.txt",
                    mime="text/plain",
                    disabled=not st.session_state.translation,
                    type="secondary"
                )
        except Exception:
            st.error("Файл перевода не найден.")
            st.download_button(
                label="📥 Скачать текст перевод (.txt)",
                data="",
                file_name="translation.txt",
                disabled=True
            )
    # Кнопка: Скачать аудио
    with col_download2:
        if os.path.exists(OUTPUT_TTS_FILE) and st.session_state.translation:
            with open(OUTPUT_TTS_FILE, "rb") as f:
                st.download_button(
                    label="🎧 Скачать аудио перевода (.mp3)",
                    data=f,
                    file_name=f"translation audio - {datetime.now().strftime('%d.%m.%Y %H.%M.%S')}.mp3",
                    mime="audio/mpeg",
                    disabled=False,
                    type="secondary"
                )
        else:
            st.download_button(
                label="🔊 Скачать аудио перевода (.mp3)",
                data="",
                file_name="output_speech.mp3",
                disabled=True
            )

# Сброс
if st.button("🗑️ Очистить всё", type="primary"):
    st.session_state.transcript = ""
    st.session_state.translation = ""
    st.session_state.uploaded_file = None
    if os.path.exists(INPUT_TTS_FILE):
        os.remove(INPUT_TTS_FILE)
    if os.path.exists(UPLOADED_AUDIO):
        os.remove(UPLOADED_AUDIO)
    if os.path.exists(RECORDED_FILE):
        os.remove(RECORDED_FILE)
    if os.path.exists(OUTPUT_TTS_FILE):
        os.remove(OUTPUT_TTS_FILE)
    if os.path.exists(OUTPUT_TXT_FILE):
        os.remove(OUTPUT_TXT_FILE)
    st.rerun()

