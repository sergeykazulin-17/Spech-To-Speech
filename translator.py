# translator.py
from deep_translator import GoogleTranslator


def translate_text(text, source_lang="auto", target_lang="en"):
    #if not text:
    #    return ""
    try:
        translated = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
        #print(f"Перевод: {translated}")
        return translated
    except Exception as e:
        return f"Ошибка перевода: {str(e)}"
    