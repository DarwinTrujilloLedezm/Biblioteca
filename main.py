from biblioteca import Biblioteca

biblioteca = Biblioteca()

def menu():
    print("\n=== SISTEMA DE BIBLIOTECA ===")
    print("1. Agregar libro")
    print("2. Registrar usuario")
    print("3. Prestar libro")
    print("4. Devolver libro")
    print("5. Ver libros")
    print("6. Ver resumen del grafo")
    print("7. Ver interacciones de un usuario")
    print("8. Ver usuarios de un libro")
    print("9. Recomendaciones para un usuario")
    print("10. Salir")

while True:
    menu()
    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        titulo = input("Título: ")
        autor = input("Autor: ")
        codigo = input("Código: ")
        biblioteca.agregar_libro(titulo, autor, codigo)

    elif opcion == "2":
        nombre = input("Nombre del usuario: ")
        biblioteca.registrar_usuario(nombre)

    elif opcion == "3":
        codigo = input("Código del libro: ")
        usuario = input("Nombre del usuario: ")
        biblioteca.prestar_libro(codigo, usuario)

    elif opcion == "4":
        codigo = input("Código del libro: ")
        usuario = input("Nombre del usuario: ")
        biblioteca.devolver_libro(codigo, usuario)

    elif opcion == "5":
        biblioteca.mostrar_libros()

    elif opcion == "6":
        biblioteca.ver_resumen_grafo()

    elif opcion == "7":
        usuario = input("Nombre del usuario: ")
        biblioteca.ver_interacciones_usuario(usuario)

    elif opcion == "8":
        codigo = input("Código del libro: ")
        biblioteca.ver_usuarios_de_libro(codigo)

    elif opcion == "9":
        usuario = input("Nombre del usuario: ")
        k = input("¿Cuántas recomendaciones quieres? (defecto 5): ")
        try:
            k = int(k)
        except:
            k = 5
        biblioteca.recomendar_para_usuario(usuario, k)

    elif opcion == "10":
        print("👋 Saliendo del sistema...")
        break

    else:
        print("❌ Opción inválida.")
