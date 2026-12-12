# Menú interactivo de Nadir: une todas las herramientas.

# --- Importaciones ---
from nadir_agent.tools.translate import translate_file
from nadir_agent.tools.download_image import download_image
from nadir_agent.tools.solve_image import solve_problem
from nadir_agent.tools.transcribe import transcribe
from nadir_agent.agent import new_conversation, chat


# Función que pide un dato con input() y lo devuelve limpio.
def clean_input(prompt):
    response = input(prompt).strip().strip('"') # .strip() quita los espacios de los lados. .strip('"') quita las comillas que se puedan autoañadir.
    return response


# Función que muestra el menú, el título de Nadir y las opciones numeradas.
def show_menu():
    print("\n   NADIR   ")
    print("1. Traducir un texto (archivo JSON)")
    print("2. Descargar una imagen desde una URL")
    print("3. Resolver un problema a partir de una imagen")
    print("4. Transcribir un archivo de audio")
    print("5. Resolver un problema desde una URL")
    print("6. Hablar con Nadir")
    print("0. Salir\n")


# Función por tarea:
#   Función que pide la ruta del JSON con clean_input y llama a translate_file.
def handle_translate():
    path = clean_input("Ruta del archivo JSON: ")
    if not path:    # Si no se ha escrito nada...
        print("No has escrito ninguna ruta.")
        return
    translate_file(path) # Llamada a la herramienta.


#   Función que pide la URL y llama a download_image.
def handle_download():
    url = clean_input("URL de la imagen: ")
    if not url:
        print("No has escrito ninguna URL.")
        return
    download_image(url)


#   Función que pide la ruta de la imagen, llama a solve_problem.
def handle_solve():
    path = clean_input("Ruta de la imagen: ")
    if not path:
        print("No has escrito ninguna ruta.")
        return
    answer = solve_problem(path)
    if answer is not None:
        print("\nRespuesta de Nadir: ")
        print(answer)

#   Función que pide la ruta del audio, llama a transcribe y, si el texto no es None, lo muestra con el título.
def handle_transcribe():
    path = clean_input("Ruta del archivo de audio: ")
    if not path:
        print("No has escrito ninguna ruta.")
        return
    transcription = transcribe(path)
    if transcription is not None:
        print("\nTranscripción: ")
        print(transcription)

#   Función que pide una URL, descarga la imagen y resuelve el problema.
def handle_solve_url():
    url = clean_input("URL de la imagen: ")
    if not url:
        print("No has escrito ninguna URL.")
        return
    image_path = download_image(url)
    if image_path is None:  # La descarga falló o se canceló: download_image ya ha avisado.
        return
    answer = solve_problem(image_path)
    if answer is not None:
        print("\nRespuesta de Nadir:")
        print(answer)

# Conversación libre con Nadir. Se sale escribiendo "salir".
def handle_chat():
    messages = new_conversation()   # Una conversación nueva cada vez que se entra.
    print("Habla con Nadir. Escribe 'salir' para volver al menú.")

    while True:
        text = clean_input("Tú: ")
        if not text:
            continue    # Vuelve a pedir, sin llamar al modelo.
        elif text.lower() == "salir":
            break

        reply = chat(messages, text)
        print(f"\nNadir: {reply}\n")


# Función con el bucle principal.
def run_menu():
    while True:
        show_menu()
        option = clean_input("\nElige una opción: ")
        if option == "1":
            handle_translate()
        elif option == "2":
            handle_download()
        elif option == "3":
            handle_solve()
        elif option == "4":
            handle_transcribe()
        elif option == "5":
            handle_solve_url()
        elif option == "6":
            handle_chat()    
        elif option == "0":
            print("\n¡Hasta pronto!")
            break
        else:
            print("\nOpción no válida. Elige un número del 0 al 6.\n")

        


    
