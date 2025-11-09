from biblioteca import Biblioteca

biblioteca = Biblioteca()

while True:
    print("\n=== SISTEMA DE BIBLIOTECA ===")
    print("1. Agregar libro")
    print("2. Registrar usuario")
    print("3. Prestar libro")
    print("4. Devolver libro")
    print("5. Ver libros")
    print("6. Salir")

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
        print("👋 Saliendo del sistema...")
        break

    else:
        print("❌ Opción inválida.")
