from libro import Libro
from usuario import Usuario

class Biblioteca:
    def __init__(self):
        self.libros = []
        self.usuarios = []

    def agregar_libro(self, titulo, autor, codigo):
        self.libros.append(Libro(titulo, autor, codigo))
        print(f"✅ Libro '{titulo}' agregado con éxito.")

    def registrar_usuario(self, nombre):
        self.usuarios.append(Usuario(nombre))
        print(f"✅ Usuario '{nombre}' registrado correctamente.")

    def prestar_libro(self, codigo, nombre_usuario):
        libro = next((l for l in self.libros if l.codigo == codigo), None)
        usuario = next((u for u in self.usuarios if u.nombre == nombre_usuario), None)

        if not libro:
            print("❌ Libro no encontrado.")
            return
        if not usuario:
            print("❌ Usuario no registrado.")
            return
        if not libro.disponible:
            print("⚠️ El libro ya está prestado.")
            return

        libro.disponible = False
        usuario.libros_prestados.append(libro)
        print(f"📖 '{libro.titulo}' fue prestado a {usuario.nombre}.")

    def devolver_libro(self, codigo, nombre_usuario):
        usuario = next((u for u in self.usuarios if u.nombre == nombre_usuario), None)
        if not usuario:
            print("❌ Usuario no encontrado.")
            return

        libro = next((l for l in usuario.libros_prestados if l.codigo == codigo), None)
        if not libro:
            print("❌ Ese usuario no tiene el libro.")
            return

        libro.disponible = True
        usuario.libros_prestados.remove(libro)
        print(f"✅ '{libro.titulo}' devuelto por {usuario.nombre}.")

    def mostrar_libros(self):
        if not self.libros:
            print("📚 No hay libros registrados todavía.")
            return
        for libro in self.libros:
            print(libro)
