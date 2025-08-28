"""Whisper"""
import sounddevice as sd
import numpy as np
import scipy.io.wavfile
import whisper
import shutil
import os
try:
    model = whisper.load_model("base")
except Exception as e:
    print("Error loading Whisper model:", e)

def record_until_silent(filename="temp.wav", samplerate=16000, silence_threshold=100, silence_duration=5):
    print("You can speak now")
    chunk_duration = 1 
    chunk_samples = int(samplerate * chunk_duration)
    silence_chunks_needed = int(silence_duration / chunk_duration)
    silent_chunks = 0
    recording = []
    with sd.InputStream(samplerate=samplerate, channels=1, dtype='int16') as stream:
        while True:
            chunk, _ = stream.read(chunk_samples)
            recording.append(chunk)
            if np.abs(chunk).mean() < silence_threshold:
                silent_chunks += 1
            else:
                silent_chunks = 0
            if silent_chunks >= silence_chunks_needed:
                break
    audio_data = np.concatenate(recording, axis=0)
    try:
        scipy.io.wavfile.write(filename, samplerate, audio_data)
        print("Recorded")
    except Exception as e:
        print("Error writing audio file:", e)

def get_next_filename(folder="./audio_files", prefix="temp", ext="wav"):
    i = 1
    while os.path.exists(os.path.join(folder, f"{prefix}{i}.{ext}")):
        i += 1
    return os.path.join(folder, f"{prefix}{i}.{ext}")

def listen_to_user_whisper(audio_file):
    temp_input_filename = "uploaded_audio_temp.wav"
    with open(temp_input_filename, "wb") as f:
        shutil.copyfileobj(audio_file, f)

    try:
        result = model.transcribe(temp_input_filename, fp16=False)
        text = result["text"].strip()

        new_filename = get_next_filename(folder="audio_files")
        shutil.copy(temp_input_filename, new_filename)

        return text

    except Exception as e:
        print("Error during transcription:", e)
        return ""
    finally:
        if os.path.exists(temp_input_filename):
            os.remove(temp_input_filename)

