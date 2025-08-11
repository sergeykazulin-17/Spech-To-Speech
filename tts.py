import asyncio
import edge_tts
import os

async def text_to_speech(text, output_file, voice="en-US-JennyNeural"):
    # Если файл существует — попробуем удалить
    if os.path.exists(output_file):
        try:
            os.chmod(output_file, 0o777)
            os.remove(output_file)
        except PermissionError:
            print(f"[TTS] Файл занят, не удаляется: {output_file}")
            raise
        except Exception as e:
            print(f"[TTS] Ошибка удаления {output_file}: {e}")

    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_file)
    
    # Проверка: файл создан и не пустой
    if os.path.exists(output_file):
        print(f"[TTS] Файл создан: {output_file}, размер: {os.path.getsize(output_file)} байт")
    else:
        print(f"[TTS] ОШИБКА: файл НЕ создан: {output_file}")
    
    print(f"Аудио сохранено: {output_file}")

def tts_sync(text, output_file, voice="en-US-JennyNeural"):
    try:
        asyncio.run(text_to_speech(text, output_file, voice))
    except PermissionError:
        raise Exception(f"Нет доступа к файлу: {output_file}. Закрой другие программы, использующие его.")
    except Exception as e:
        raise Exception(f"TTS ошибка: {str(e)}")