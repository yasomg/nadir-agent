# Ajustes de Nadir:
# -----------------


# LM Studio:
LLM_SERVER_URL = "http://127.0.0.1:1234/v1"

LLM_API_KEY = "lm-studio"   # El servidor local no necesita una clave real, pero la librería pide un texto.

LLM_MODEL = "google/gemma-4-e4b"

LLM_TIMEOUT = 300   # Segúndos máximos de espera a que el modelo responda. 5 min.



# Transcripción (onnx-asr):
ASR_MODEL = "nemo-parakeet-tdt-0.6b-v3"

ASR_QUANTIZATION = "int8"

ASR_SAMPLE_RATE = 16000



# Descarga de imágenes:
DOWNLOADS_DIR = "downloads"
DOWNLOAD_TIMEOUT = 20
# Identifica a Nadir ante las webs (nombre/versión, contacto y librería).
USER_AGENT = "nadir-agent/0.1 (https://github.com/yasomg/nadir-agent) httpx/0.29.0"