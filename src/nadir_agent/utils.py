# Funciones de ayuda que usan varias herramientas de Nadir.


# Función que hace una pregunta de sí/no al usuario y devuelve True (sí) o False (no).
def confirm(question):
    response_yes = ("s", "si", "sí")
    response_no = ("n", "no")

    while True:
        print(question)
        print(" - Sí")
        print(" - No")
        response = input("Respuesta: ")
        clean_response = response.lower().strip()

        if clean_response in response_yes:
            return True  
        elif clean_response in response_no:
            return False
        else:
            print("Responde con: 's' o 'n', por favor.")
