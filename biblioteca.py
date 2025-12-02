# biblioteca.py
from libro import Libro
from usuario import Usuario
from grafo import Graph
from datetime import datetime

class Biblioteca:
    def __init__(self):
        self.libros = []
        self.usuarios = []
        self.grafo = Graph()

    def agregar_libro(self, titulo, autor, codigo):
        # evitar duplicados por código
        if any(l.codigo == codigo for l in self.libros):
            print(f"⚠️ Ya existe un libro con código {codigo}.")
            return
        libro = Libro(titulo, autor, codigo)
        self.libros.append(libro)
        # agregar nodo libro al grafo
        self.grafo.add_node('libro', codigo, {'titulo': titulo, 'autor': autor})
        print(f"✅ Libro '{titulo}' agregado con éxito.")

    def registrar_usuario(self, nombre):
        if any(u.nombre == nombre for u in self.usuarios):
            print(f"⚠️ Usuario '{nombre}' ya registrado.")
            return
        usuario = Usuario(nombre)
        self.usuarios.append(usuario)
        # agregar nodo usuario al grafo
        self.grafo.add_node('usuario', nombre, {'nombre': nombre, 'registrado': datetime.now()})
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

        # registrar en el grafo (usuario -> libro) y actualizar co-ocurrencias
        self.grafo.record_loan(usuario.nombre, libro.codigo, {'tipo':'prestó', 'fecha': datetime.now()})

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

        # registrar evento devolución en el grafo
        self.grafo.record_return(usuario.nombre, libro.codigo, {'tipo':'devolvió', 'fecha': datetime.now()})

    def mostrar_libros(self):
        if not self.libros:
            print("📚 No hay libros registrados todavía.")
            return
        for libro in self.libros:
            print(libro)

    # --------- Funciones nuevas que interactúan con el grafo ----------
    def ver_resumen_grafo(self):
        self.grafo.print_graph_summary()

    def ver_interacciones_usuario(self, nombre_usuario):
        if not any(u.nombre == nombre_usuario for u in self.usuarios):
            print("❌ Usuario no registrado.")
            return
        books = self.grafo.get_books_of_user(nombre_usuario)
        if not books:
            print("ℹ️ El usuario no tiene interacciones registradas.")
            return
        print(f"Interacciones de {nombre_usuario}:")
        for book_id, events in books.items():
            # obtener título si existe
            titulo = next((l.titulo for l in self.libros if l.codigo == book_id), book_id)
            for e in events:
                tipo = e.get('tipo', '')
                fecha = e.get('fecha', '')
                print(f" - {tipo} -> {book_id} ({titulo}) en {fecha}")

    def ver_usuarios_de_libro(self, codigo_libro):
        if not any(l.codigo == codigo_libro for l in self.libros):
            print("❌ Libro no registrado.")
            return
        users = self.grafo.get_users_of_book(codigo_libro)
        if not users:
            print("ℹ️ Nadie ha interactuado con ese libro aún.")
            return
        print(f"Usuarios que interactuaron con {codigo_libro}:")
        for u, events in users.items():
            print(f" - {u}: {len(events)} eventos")

    def recomendar_para_usuario(self, nombre_usuario, k=5):
        if not any(u.nombre == nombre_usuario for u in self.usuarios):
            print("❌ Usuario no registrado.")
            return []
        recs = self.grafo.recommend_books_for_user(nombre_usuario, top_k=k)
        if not recs:
            print("ℹ️ No hay recomendaciones disponibles por ahora.")
            return []
        # mapear ids a títulos cuando sea posible
        recs_titulos = []
        for codigo in recs:
            titulo = next((l.titulo for l in self.libros if l.codigo == codigo), codigo)
            recs_titulos.append((codigo, titulo))
        print(f"Recomendaciones para {nombre_usuario}:")
        for c,t in recs_titulos:
            print(f" - {c} → {t}")
        return recs_titulos
