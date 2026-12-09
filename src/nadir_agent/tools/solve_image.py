# Herramienta de Nadir: resolver un problema a partir de una imagen.

# --- Importaciones ---
import base64   # Convierte bytes en texto
import mimetypes    # Conocer el tipo de imagen por su extensión.
from pathlib import Path
from nadir_agent.llm import ask


# Constantes:
SUPPORTED_IMAGE_TYPES = ("image/png", "image/jpeg", "image/webp")  # Tupla con los tipos de imagen que acepta LM Studio.
SOLVE_INSTRUCTIONS = """Analiza la imagen siguiendo estos pasos, en este orden:
1. Antes de resolver nada, copia el enunciado exactamente como lo lees en la imagen.
2. Si hay partes que no se leen con claridad, indica cuáles y no las resuelvas. Si no puedes leer la imagen, dilo. NO TE INVENTES NADA.
3. Identifica qué tipo de problema es (matemático, de lógica, etc.).
4. Resuélvelo mostrando los pasos. NO TE INVENTES NADA.
5. Comprueba el resultado. Si la imagen incluye soluciones, compara tu resultado con ellas y di si coinciden.

Si tu resultado no coincide con la solución de la imagen, revisa primero si has leído bien el enunciado y dilo.

Si la imagen no contiene ningún problema, no sigas los pasos: dilo en una frase y describe brevemente lo que ves.

Formato de la respuesta: texto plano, sin Markdown ni LaTeX (sin asteriscos, almohadillas ni símbolos como $ o \\frac), en español. 
Escribe la respuesta una sola vez, sin repetirla al final."""

# Función que convierte una imagen en una data URL y la devuelve.
def encode_image(path: str):
    image_type = mimetypes.guess_type(path)[0]   #  Tipo de la imagen según su extensión. guess_type devuelve (tipo, codificación) y [0] coge el tipo.
    image_bytes = Path(path).read_bytes()   # Lee los bytes de la imagen.
    image_base64 = base64.b64encode(image_bytes).decode("ascii")  # b64encode devuelve los bytes, y .decode("ascii") los convierte en texto normal.
    return f"data:{image_type};base64,{image_base64}"


# Función que recibe la ruta de una imagen con un problema y devuelve la respuesta del modelo (o None).
def solve_problem(path: str):
    if not Path(path).is_file():    # is_file() da True si la ruta es un archivo que existe, False si no existe o es una carpeta.
        print(f"No existe el archivo: {path}")
        return None

    image_type = mimetypes.guess_type(path)[0]
    if image_type not in SUPPORTED_IMAGE_TYPES:
        print(f"Formato no admitido ({image_type}). Usa una imagen PNG, JPEG o WebP.")
        return None

    print("Analizando imagen, esta acción puede tardar unos segundos...")

    # Lista de mensajes para el modelo. El "content" del usuario lleva dos partes: el texto y la imagen.
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": SOLVE_INSTRUCTIONS},   # Las instrucciones.
                {"type": "image_url", "image_url": {"url": encode_image(path)}}   # La imagen como data URL.
            ],
        }
    ]

    return ask(messages)
    
            



