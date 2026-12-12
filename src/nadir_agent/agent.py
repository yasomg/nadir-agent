# Convierte a Nadir en un agente: el modelo decide qué herramienta usar a partir de lo que escribe el usuario.
 
# --- Importaciones ---
import json
from nadir_agent.tools.transcribe import transcribe
from nadir_agent.tools.translate import translate_file
from nadir_agent.tools.download_image import download_image
from nadir_agent.tools.solve_image import solve_problem
from nadir_agent.llm import ask_with_tools
from nadir_agent.personality import SYSTEM_MESSAGE

# --- Constantes ---
# Descripción de las herramientas que se le envía al modelo. No ejecuta nada.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "transcribe",       # El nombre EXACTO de la función.
            "description": "Transcribe a texto un archivo de audio (m4a, mp3, wav...) que está en el ordenador del usuario.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {           # El nombre EXACTO del parámetro de la función.
                        "type": "string",
                        "description": "Ruta del archivo de audio, por ejemplo pruebas/Grabacion.m4a"
                    }
                },
                "required": ["path"]    # Qué datos son obligatorios.
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "translate_file",
            "description": "Traduce un archivo JSON que contiene 'text' (el texto) y 'target_language' (el idioma de destino), y guarda el resultado en otro JSON junto al original. El idioma de destino ya está dentro del archivo: no hace falta preguntarlo.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Ruta del archivo JSON, por ejemplo examples/translate_example.json"
                    }
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "download_image",
            "description": "Descarga una imagen de internet a la carpeta de descargas y devuelve la ruta donde se ha guardado.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL de la imagen, que empieza por http:// o https://"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "solve_problem",
            "description": "Analiza una imagen del ordenador (PNG, JPEG o WebP) y resuelve el problema que contiene, mostrando los pasos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Ruta de la imagen, por ejemplo downloads/problema.png"
                    }
                },
                "required": ["path"]
            }
        }
    },
]


# Diccionario que une el nombre de cada herramienta (texto) con su función de Python.
# Cuando el modelo pide una herramienta por su nombre, aquí se busca qué función ejecutar.
TOOL_FUNCTIONS = {
    "transcribe": transcribe,
    "translate_file": translate_file,
    "download_image": download_image,
    "solve_problem": solve_problem
}


MAX_TOOL_ROUNDS = 5 # Máximo de vueltas seguidas usando herramientas (evita un bucle infinito si el modelo no para de pedir herramientas).


# Función que ejecuta la herramienta que pide el modelo y devuelve el resultado como TEXTO.
# Si algo falla, devuelve un texto explicando el error (para que el modelo se lo cuente al usuario).
def run_tool(tool_call):
    name = tool_call.function.name  # Nombre de la herramienta.
    try:
        arguments = json.loads(tool_call.function.arguments)    # Convierte el texto de los argumentos en un diccionario.
    except json.JSONDecodeError:
        return "Error: los datos para la herramienta no son un JSON válido."

    function = TOOL_FUNCTIONS.get(name) # .get devuelve None si el nombre no existe (en vez de dar error).
    if function is None:
        return f"Error: no existe la herramienta {name}."

    print(f"Se está utilizando la herramienta {name}.")

    try:
        result = function(**arguments)  # ** convierte {"path": "x"} en path="x" y ejecuta la función.
    except TypeError:  # Salta si el modelo manda datos con otro nombre.
        return f"Error: datos incorrectos para la herramienta {name}."

    if result is None:
        return "La herramienta no se ha completado: el usuario la canceló o hubo un error (el aviso de la terminal indica cuál). No supongas la causa; si hace falta, pregúntale al usuario."

    return str(result)


# Función que devuelve una conversación nueva: una lista con un único mensaje, la personalidad.
def new_conversation():
    personality = [{"role": "system", "content": SYSTEM_MESSAGE}]
    return personality


# Función que recibe la conversación y lo que ha escrito el usuario. Devuelve el texto de Nadir.
def chat(messages: list, user_text):
    messages.append({"role": "user", "content": user_text})     # Añade el mensaje del usuario al final de la conversación sin borrar lo anterior. Esto le da memoria a Nadir.
    for _ in range(MAX_TOOL_ROUNDS):    # El _ significa "no necesito el número de vuelta". Como máximo da 5 vueltas.
        message = ask_with_tools(messages, TOOLS)   # Envía TODA la conversación + la lista de herramientas.
        if message is None:
            return "No se ha podido obtener respuesta del modelo."

        if not message.tool_calls:  # Si no pide herramientas, es la respuesta final.
            messages.append({"role": "assistant", "content": message.content})
            return message.content

        # Si llega aquí, el modelo ha pedido una o varias herramientas.
        # 1. Guardar en la conversación lo que ha pedido el modelo (para que lo vea en la siguiente vuelta).
        tool_calls_list = []
        for tool_call in message.tool_calls:
            tool_calls_list.append({
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments
                }
            })

        messages.append({"role": "assistant", "content": message.content, "tool_calls": tool_calls_list})

        # 2. Ejecutar cada herramienta y guardar su resultado, unido a su petición por el id.
        for tool_call in message.tool_calls:
            result = run_tool(tool_call)
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})

    return "Se han usado demasiadas herramientas seguidas."


