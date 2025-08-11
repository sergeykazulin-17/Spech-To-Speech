# transcriber.py
from faster_whisper import WhisperModel
import os

class FasterWhisperTranscriber:
    def __init__(self, model_path="small", device="auto", compute_type="auto"):
        """
        :param model_path: путь к локальной модели, например "./models/small"
        """
        if not os.path.exists(model_path):
            raise Exception(f"Папка модели не найдена: {model_path}")

        try:
            self.model = WhisperModel(
                model_size_or_path=model_path,   # путь к папке
                device=device,
                compute_type=compute_type,
                local_files_only=True            # не искать в Hugging Face
            )
            print(f"[Whisper] Модель загружена из: {model_path}")
        except Exception as e:
            raise Exception(f"Ошибка загрузки модели: {e}")

    def transcribe_file(self, file_path, language=None):
        """
        Транскрибация аудиофайла
        """
        try:
            segments, info = self.model.transcribe(
                file_path,
                language=language,
                beam_size=5,
                vad_filter=True,
                word_timestamps=False
            )
            text = " ".join([seg.text for seg in segments]).strip()
            return text
        except Exception as e:
            raise Exception(f"Ошибка транскрибации: {str(e)}")