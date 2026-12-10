# Herramienta de Nadir: traducir un texto leído de un archivo JSON y guardar el resultado en otro JSON.

# --- Importaciones ---
import json
from pathlib import Path
from nadir_agent.llm import ask
from nadir_agent.utils import confirm


# --- Constantes ---
TRANSLATE_INSTRUCTIONS = '''Traduce fielmente al idioma indicado, sin añadir ni quitar información, NO TE INVENTES NADA.
Responde SOLO con la traducción, sin explicaciones ni comillas.
Mantén el tono y el formato original.
'''

REQUIRED_KEYS = ("text", "target_language")


# Función que lee el JSON de entrada y devuelve el diccionario (o None si algo falla).
def load_request(path: str):
    if not Path(path).is_file():
        print(f"No existe el archivo: {path}")
        return None

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

    except json.JSONDecodeError:
        print("El archivo no es un JSON válido. Comprueba el archivo.")
        return None

    for key in REQUIRED_KEYS:
        if key not in data:
            print(f"Falta la clave: {key}")
            return None
    return data

# Función que pide la traducción de un modelo y devuelve el texto traducido (o None).
def translate_text(text: str, target_language: str):
    messages = [
        {"role": "system",
        "content": TRANSLATE_INSTRUCTIONS},
        {"role": "user",
        "content": f"Traduce al {target_language}:\n{text}"}
    ]

    return ask(messages)

# Función principal: lee, traduce, guarda y devuelve la ruta del resultado (o None).
def translate_file(path: str):
    # 1. Leer y comprobar el JSON de entrada.
    data = load_request(path)
    if data is None:
        return None

    # 2. Ruta de salida y permiso para sobrescribir, ANTES de traducir (para no hacer el trabajo en balde).
    output_path = Path(path).with_name(Path(path).stem + "_translated.json")    # (.stem es el nombre sin extensión: "translate_example").

    if output_path.exists():
        if not confirm(f"Ya existe el archivo {output_path}. ¿Quieres sobrescribirlo?"):
            print("Traducción cancelada. No se ha sobrescrito el archivo.")
            return None

    # 3. Traducir.
    print("Traduciendo. Esta acción puede tardar unos segundos...")
       
    translation = translate_text(data["text"], data["target_language"])
    if translation is None:
        return None
    
    # 4. Guardar el resultado: lo que había en la entrada + la traducción.
    result = {
        "text": data["text"],
        "target_language": data["target_language"],
        "translation": translation
    }

    # Guardar en el archivo de salida ("w" = escribir, lo crea si no existe).
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    
    print(f"Traducción guardada en: {output_path.resolve()}")   # .resolve() convierte la ruta relativa en la absoluta.
    return output_path


