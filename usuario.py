class Usuario:
    def __init__(self, nombre):
        self.nombre = nombre
        self.libros_prestados = []

    def __str__(self):
        return f"Usuario: {self.nombre}, Libros prestados: {len(self.libros_prestados)}"
