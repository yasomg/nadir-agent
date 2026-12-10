# Conexión de Nadir con LM Studio:

# --- Importaciones ---
from openai import OpenAI, NotFoundError, APIStatusError, APIConnectionError, APITimeoutError
from nadir_agent.config import LLM_SERVER_URL, LLM_API_KEY, LLM_MODEL, LLM_TIMEOUT


# Función que crea y devuelve el cliente que se conecta a LM Studio.
def create_client():
    client = OpenAI(base_url=LLM_SERVER_URL, api_key=LLM_API_KEY, timeout=LLM_TIMEOUT, max_retries=0)
    return client


# Función que hace la petición a LM Studio y devuelve el MENSAJE COMPLETO de respuesta (o None si falla).
# El mensaje tiene .content (el texto) y .tool_calls (las herramientas que pide el modelo, o None).
# tools=None es un valor por defecto: si quien llama no pasa herramientas, vale None.
def request_completion(messages, tools=None):
    try:
        client = create_client()

        # Sin herramientas no se envía el campo tools, para no mandar a LM Studio un campo vacío.
        if tools is None:
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages
            )
        else:
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                tools=tools
            )

        # LM Studio, con un solo modelo cargado, ignora el nombre pedido y responde con el que tenga cargado.
        # response.model indica qué modelo ha contestado de verdad.
        if response.model != LLM_MODEL:
            print(f"Aviso: has pedido el modelo {LLM_MODEL}, pero ha respondido {response.model}.")
            print("Revisa LLM_MODEL en config.py ('API Model Identifier' en LM Studio).")

        return response.choices[0].message     # El mensaje completo, sin .content

    except NotFoundError:
        print(f"No se encontró el modelo {LLM_MODEL}.")
        print("Comprueba el nombre del modelo ('API Model Identifier' en LM Studio).")
        return None

    except APIStatusError as error:
        print(f"El servidor rechazó la petición (código {error.status_code}).")
        return None

    except APITimeoutError:     # Va antes que APIConnectionError porque es su "hijo".
        print("El modelo ha tardado demasiado en responder.")
        print("Prueba con una petición más sencilla o aumenta LLM_TIMEOUT en config.py.")
        return None

    except APIConnectionError:
        print("No se pudo conectar con el servidor de LM Studio.")
        print("Comprueba que el servidor está encendido (Status: Running)")
        print(f"y que la dirección es correcta: {LLM_SERVER_URL}")
        return None


# Función que recibe la lista de mensajes y devuelve solo el texto de la respuesta (o None).
# La usan las herramientas (traducir, resolver imagen...).
def ask(messages):
    message = request_completion(messages)
    if message is None:
        return None
    return message.content


# Función para el agente: recibe los mensajes y la lista de herramientas,
# y devuelve el mensaje completo (con .content y .tool_calls), o None.
def ask_with_tools(messages, tools):
    return request_completion(messages, tools)
    
    
