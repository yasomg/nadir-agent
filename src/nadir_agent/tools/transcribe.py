# Herramienta de Nadir: transcribir un archivo de audio a texto.

# --- Importaciones ---
import av   # librería que abre archivos de audio y vídeo, los decodifica y los convierte.
import numpy as np
import onnx_asr # librería que transcribe
from pathlib import Path
from nadir_agent.config import ASR_MODEL, ASR_QUANTIZATION, ASR_SAMPLE_RATE


# Modelo de voz. Empieza vacío (None) y se carga la primera vez que se necesita.
model = None


# Función que devuelve el modelo de voz y lo carga solo la primera vez.
def get_model():
    global model    # Usa la variable "model" de fuera de la función, no una nueva.
    if model is None:
        print("Cargando el modelo de voz, puede tardar unos segundos...")
        model = onnx_asr.load_model(model=ASR_MODEL, quantization=ASR_QUANTIZATION)
    return model


# Función que recibe la ruta de un audio y devuelve el audio en mono, a 16000 Hz, como array de numpy.
def load_audio(path):
    with av.open(path) as file:
        # Conversor que pasa el audio a números con decimales, mono y 16000 Hz.
        resampler = av.AudioResampler(format="flt", layout="mono", rate=ASR_SAMPLE_RATE)

        chunks = [] # Aquí se guardan los trozos ya convertidos.
        
        for frame in file.decode(audio=0):  # Saca el audio frame a frame (primera pista de audio)
            for chunk in resampler.resample(frame):
                chunks.append(chunk.to_ndarray())

        for chunk in resampler.resample(None):  # None: "ya no hay más, entrégame lo que queda".
            chunks.append(chunk.to_ndarray())

    # Une todos los trozos en uno y coge su única fila: una lista simple de números.
    audio = np.concatenate(chunks, axis=1)[0]
    return audio


# Función que recibe la ruta de un audio y devuelve el texto transcrito.
def transcribe(path):
    if not Path(path).is_file():    # is_file() da True si la ruta es un archivo que existe, False si no existe o es una carpeta.
        print(f"No existe el archivo de audio: {path}")
        return None

    audio = load_audio(path)
    text = get_model().recognize(audio, sample_rate=ASR_SAMPLE_RATE)
    return text

    