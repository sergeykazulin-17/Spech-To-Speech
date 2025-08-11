# recorder.py
import pyaudio
import wave
import threading
import time


class AudioRecorder:
    def __init__(self, filename="recorded_audio.wav"):
        self.filename = filename
        self.is_recording = False
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.frames = []

    def start_recording(self):
        self.is_recording = True
        self.frames = []
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=1024
        )
        print("Запись началась...")

        def record():
            while self.is_recording:
                data = self.stream.read(1024)
                self.frames.append(data)

        self.thread = threading.Thread(target=record)
        self.thread.start()

    def stop_recording(self):
        if not self.is_recording:
            return
        self.is_recording = False
        self.thread.join()
        self.stream.stop_stream()
        self.stream.close()

        # Сохраняем в WAV
        wf = wave.open(self.filename, 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
        wf.setframerate(16000)
        wf.writeframes(b''.join(self.frames))
        wf.close()
        print(f"Запись сохранена: {self.filename}")

        self.audio.terminate()