# Herramienta de Nadir: descargar una imagen desde una URL.

# --- Importaciones ---
import httpx    # Librería que hace las peticiones a las webs, la que descarga.
import mimetypes    # Sabe qué extensión corresponde a cada tipo de archivo.
from pathlib import Path    # Clase para trabajar con rutas.
from urllib.parse import urlparse   # Separa una URL en sus partes.
from nadir_agent.utils import confirm
from nadir_agent.config import DOWNLOADS_DIR, DOWNLOAD_TIMEOUT, USER_AGENT


# Función que decide el nombre con el que se guarda la imagen y lo devuelve.
def build_file_name(url: str, content_type: str):
    url_path = Path(urlparse(url).path) # urlparse(url) separa la URL en partes. .path coge solo la ruta. Path() convierte esa ruta en objeto.
    file_name = url_path.name    # El final de la ruta. Ej: gato.png

    if not url_path.suffix:  # .suffix es la extensión con el punto: ".png" .  Si no tiene extensión (o el nombre está vacío)...
        extension = mimetypes.guess_extension(content_type)    # Saca la extensión que corresponde (o None si no lo conoce)
        if extension is None:
            extension = ""  # Si no conoce el tipo, se guarda sin extensión.
        file_name = "image" + extension     # Nombre genérico: "image.png" o "image" si no hay extensión.

    return file_name


# Función que descarga la imagen, la guarda en DOWNLOADS_DIR y devuelve la ruta (o None si no se pudo).
def download_image(url: str):
    # Comprobar que la URL es de una web:
    if not url.startswith(("http://", "https://")):
        print("La URL debe empezar por http:// o https://")
        return None

    # Pedir confirmación antes de descargar:
    if not confirm(f"¿Quieres descargar la imagen desde esta URL: {url}?"):
        print("Descarga cancelada.")
        return None

    # Descargar:
    try:
        # httpx.get hace la petición a la web y guarda la respuesta en response. headers: las cabeceras de la petición, aquí la identificación de Nadir.
        response = httpx.get(url, timeout=DOWNLOAD_TIMEOUT, follow_redirects=True, headers={"User-Agent": USER_AGENT})
        response.raise_for_status()   # Provoca un error si la web respondió 404, 500...
    except httpx.HTTPStatusError as error:
        print(f"La web respondió con un error (código {error.response.status_code}).") 
        return None
    except httpx.RequestError:  # Sin internet, dominio inexistente, tiempo agotado ...
        print("No se pudo conectar con la web. Comprueba la URL y tu conexión.")
        return None

    # Comprobar que lo descargado es una imagen:
    content_type = response.headers.get("content-type", "").split(";")[0].strip() # .split(";")[0] se queda con lo de antes del ";" y .strip() quita espacios. Ej: "image/png; charset=binary" -> "image/png"
    if not content_type.startswith("image/"):
        print(f"La URL no es una imagen (tipo: {content_type}).")
        return None

    # Crear la carpeta de descargas si no existe:
    folder = Path(DOWNLOADS_DIR)
    folder.mkdir(parents=True, exist_ok=True)   # parents=True: si la ruta tuviera varias carpetas que no existen, las crea todas.  exist_ok=True: no da error si ya existe.

    # Ruta completa del archivo: carpeta / nombre:
    file_path = folder / build_file_name(url, content_type)

    # No sobrescribir sin permiso:
    if file_path.exists():
        if not confirm(f"Ya existe el archivo {file_path}. ¿Quieres sobrescribirlo?"):
            print("Descarga cancelada. No se ha sobrescrito el archivo.")
            return None

    # Guardar la imagen (los bytes descargados).
    file_path.write_bytes(response.content)

    # Avisar de dónde se ha guardado y devolver la ruta.
    print(f"Imagen guardada en: {file_path.resolve()}") # .resolve() convierte la ruta relativa en absoluta.
    return file_path
