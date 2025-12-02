# grafo.py
from collections import defaultdict, deque
from datetime import datetime

class Graph:
    def __init__(self):
        # nodos por tipo: {'usuario': {id: data}, 'libro': {id: data}}
        self.nodes = {'usuario': {}, 'libro': {}}
        # adyacencia dirigida: from_id -> to_id -> list(attrs)
        self.ady = defaultdict(lambda: defaultdict(list))
        # índice de entradas: to_id -> set(from_id)
        self.incoming_index = defaultdict(set)
        # co-ocurrencias entre libros (no dirigidas): book_a -> book_b -> weight
        self.book_cooc = defaultdict(lambda: defaultdict(int))

    # ---- Nodos ----
    def add_node(self, tipo, node_id, data=None):
        if tipo not in self.nodes:
            raise ValueError(f"Tipo inválido: {tipo}")
        if node_id in self.nodes[tipo]:
            # actualizar metadatos
            if data:
                self.nodes[tipo][node_id].update(data)
        else:
            self.nodes[tipo][node_id] = data or {}

    def remove_node(self, tipo, node_id):
        if node_id in self.nodes.get(tipo, {}):
            del self.nodes[tipo][node_id]
        # eliminar aristas salientes e entrantes
        if node_id in self.ady:
            for to in list(self.ady[node_id].keys()):
                if node_id in self.incoming_index[to]:
                    self.incoming_index[to].discard(node_id)
            del self.ady[node_id]
        for frm in list(self.ady.keys()):
            if node_id in self.ady[frm]:
                del self.ady[frm][node_id]
                if node_id in self.incoming_index:
                    self.incoming_index[node_id].discard(frm)
            if not self.ady[frm]:
                del self.ady[frm]
        if node_id in self.incoming_index:
            del self.incoming_index[node_id]
        # co-ocurrencias: si es libro, limpiar
        if tipo == 'libro':
            if node_id in self.book_cooc:
                del self.book_cooc[node_id]
            for b in list(self.book_cooc.keys()):
                if node_id in self.book_cooc[b]:
                    del self.book_cooc[b][node_id]

    # ---- Aristas / eventos ----
    def add_edge(self, from_id, to_id, attr=None):
        attr = attr or {}
        # normalizar fecha
        if 'fecha' in attr and isinstance(attr['fecha'], str):
            try:
                attr['fecha'] = datetime.fromisoformat(attr['fecha'])
            except Exception:
                try:
                    attr['fecha'] = datetime.strptime(attr['fecha'], "%Y-%m-%d %H:%M:%S")
                except Exception:
                    pass
        else:
            # si no hay fecha, añadir ahora
            if 'fecha' not in attr:
                attr['fecha'] = datetime.now()
        self.ady[from_id][to_id].append(attr)
        self.incoming_index[to_id].add(from_id)

    def remove_edge(self, from_id, to_id, match_attr=None):
        if from_id not in self.ady or to_id not in self.ady[from_id]:
            return False
        if match_attr is None:
            del self.ady[from_id][to_id]
            self.incoming_index[to_id].discard(from_id)
        else:
            old = self.ady[from_id][to_id]
            new = [a for a in old if not all(a.get(k) == v for k,v in match_attr.items())]
            if new:
                self.ady[from_id][to_id] = new
            else:
                del self.ady[from_id][to_id]
                self.incoming_index[to_id].discard(from_id)
        if not self.ady[from_id]:
            del self.ady[from_id]
        return True

    # ---- Funciones relacionadas a préstamos y co-ocurrencias ----
    def record_loan(self, user_id, book_id, attr=None):
        """Registrar préstamo: usuario -> libro y actualizar co-ocurrencias."""
        attr = attr or {}
        attr.setdefault('tipo', 'prestó')
        attr.setdefault('fecha', datetime.now())
        self.add_edge(user_id, book_id, attr)

        # actualizar co-ocurrencias: entre este libro y los demás libros que el usuario tenga historial (o prestados actualmente)
        # buscamos todos los libros a los que el usuario ha apuntado (ady[user_id].keys()) y aumentamos cooc
        user_books = set(self.ady[user_id].keys())  # incluye el que acabamos de añadir
        # para robustez, consideramos libros ya prestados por el usuario en su historial (lista de claves)
        for other in user_books:
            if other == book_id:
                continue
            # incrementar en ambas direcciones
            self.book_cooc[book_id][other] += 1
            self.book_cooc[other][book_id] += 1

    def record_return(self, user_id, book_id, attr=None):
        """Registrar devolución como evento histórico (no baja co-ocurrencias)."""
        attr = attr or {}
        attr.setdefault('tipo', 'devolvió')
        attr.setdefault('fecha', datetime.now())
        self.add_edge(user_id, book_id, attr)
        # No decrementamos co-ocurrencias: queremos historial de asociaciones

    # ---- Consultas ----
    def get_books_of_user(self, user_id):
        return dict(self.ady.get(user_id, {}))

    def get_users_of_book(self, book_id):
        return {u: self.ady[u][book_id] for u in self.incoming_index.get(book_id, set())}

    def print_graph_summary(self):
        users = len(self.nodes['usuario'])
        books = len(self.nodes['libro'])
        edges = sum(len(self.ady[f]) for f in self.ady)
        cooc_pairs = sum(len(self.book_cooc[b]) for b in self.book_cooc) // 2
        print(f"📊 Grafo: {users} usuarios, {books} libros, ~{edges} aristas usuario->libro, {cooc_pairs} pares co-ocurrencia (libro-libro)")

    # Recomendación compuesta: co-ocurrencia + filtrado colaborativo
    def recommend_books_for_user(self, user_id, top_k=5, min_shared=1):
        # libros que el usuario ya tiene en su historial (o actuales)
        user_books = set(self.ady.get(user_id, {}).keys())

        # 1) Recomendaciones por co-ocurrencia libro-libro
        score_books = defaultdict(int)
        for b in user_books:
            for neighbor, weight in self.book_cooc.get(b, {}).items():
                if neighbor in user_books:
                    continue
                score_books[neighbor] += weight  # sumar pesos

        # 2) Recomendaciones por usuarios similares (colaborativo simple)
        # encontrar otros usuarios que compartan libros con el usuario
        user_shared_count = defaultdict(int)
        for b in user_books:
            for other_user in self.incoming_index.get(b, []):
                if other_user == user_id:
                    continue
                user_shared_count[other_user] += 1

        # sumar puntaje desde libros de usuarios similares (ponderar por cuantos libros comparten)
        for other, shared in user_shared_count.items():
            if shared < min_shared:
                continue
            for b in self.ady.get(other, {}).keys():
                if b in user_books:
                    continue
                # ponderar por shared
                score_books[b] += shared

        # ordenar y devolver top_k
        ranked = sorted(score_books.items(), key=lambda x: x[1], reverse=True)
        return [b for b,_ in ranked[:top_k]]

    # helper: mostrar vecinos de libro (cooc)
    def top_cooccurring(self, book_id, top_k=5):
        neighbors = self.book_cooc.get(book_id, {})
        ranked = sorted(neighbors.items(), key=lambda x: x[1], reverse=True)
        return [b for b,_ in ranked[:top_k]]
