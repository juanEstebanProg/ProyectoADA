# estructuras.py
# Implementación manual de las estructuras centrales del proyecto.
# NO se usan collections, bisect, heapq, ni sorted() para las operaciones
# que evalúan las estructuras. Solo se usa la librería estándar para E/S y fechas.


class NodoBST:
    __slots__ = ("clave", "valor", "izq", "der")
    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.izq = None
        self.der = None


class ArbolBST:
    """Árbol Binario de Búsqueda indexado por 'clave' (id de solicitud).
    - insertar: O(h) promedio, h = altura. h ~ log n en árbol balanceado.
    - buscar:   O(h) promedio.
    - recorrido inorden: O(n) -> devuelve elementos ordenados por clave.
    """
    def __init__(self):
        self.raiz = None
        self._tam = 0

    def __len__(self):
        return self._tam

    def insertar(self, clave, valor):
        """Inserta si la clave no existe. Devuelve True si insertó, False si duplicada."""
        if self.raiz is None:
            self.raiz = NodoBST(clave, valor)
            self._tam += 1
            return True
        actual = self.raiz
        while True:
            if clave == actual.clave:
                return False  # duplicado
            elif clave < actual.clave:
                if actual.izq is None:
                    actual.izq = NodoBST(clave, valor)
                    self._tam += 1
                    return True
                actual = actual.izq
            else:
                if actual.der is None:
                    actual.der = NodoBST(clave, valor)
                    self._tam += 1
                    return True
                actual = actual.der

    def buscar(self, clave):
        """Devuelve el valor asociado o None si no existe. O(h) promedio."""
        actual = self.raiz
        while actual is not None:
            if clave == actual.clave:
                return actual.valor
            actual = actual.izq if clave < actual.clave else actual.der
        return None

    def existe(self, clave):
        return self.buscar(clave) is not None

    def eliminar(self, clave):
        """Eliminación clásica por reemplazo con sucesor inorden."""
        self.raiz = self._eliminar(self.raiz, clave)

    def _eliminar(self, nodo, clave):
        if nodo is None:
            return None
        if clave < nodo.clave:
            nodo.izq = self._eliminar(nodo.izq, clave)
            return nodo
        if clave > nodo.clave:
            nodo.der = self._eliminar(nodo.der, clave)
            return nodo
        # encontrado
        if nodo.izq is None:
            self._tam -= 1
            return nodo.der
        if nodo.der is None:
            self._tam -= 1
            return nodo.izq
        # dos hijos: sucesor inorden = mínimo del subárbol derecho
        sucesor = nodo.der
        while sucesor.izq is not None:
            sucesor = sucesor.izq
        nodo.clave = sucesor.clave
        nodo.valor = sucesor.valor
        nodo.der = self._eliminar_min(nodo.der)
        return nodo

    def _eliminar_min(self, nodo):
        if nodo.izq is None:
            self._tam -= 1
            return nodo.der
        nodo.izq = self._eliminar_min(nodo.izq)
        return nodo

    def inorden(self):
        """Generador: recorrido inorden iterativo (claves ascendentes)."""
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izq
            actual = pila.pop()
            yield (actual.clave, actual.valor)
            actual = actual.der

    def inorden_reverso(self):
        """Recorrido inorden inverso (claves descendentes)."""
        pila = []
        actual = self.raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.der
            actual = pila.pop()
            yield (actual.clave, actual.valor)
            actual = actual.izq


class NodoLista:
    __slots__ = ("valor", "sig")
    def __init__(self, valor):
        self.valor = valor
        self.sig = None


class ListaEnlazada:
    """Lista enlazada simple con puntero al inicio y al final.
    - insertar_al_final: O(1)
    - eliminar_valor (por comparación con un campo): O(n)
    - recorrer: O(n)
    Se usa para mantener solicitudes por estado.
    """
    def __init__(self):
        self.cabeza = None
        self.cola = None
        self._tam = 0

    def __len__(self):
        return self._tam

    def esta_vacia(self):
        return self.cabeza is None

    def insertar_al_final(self, valor):
        nuevo = NodoLista(valor)
        if self.cola is None:
            self.cabeza = self.cola = nuevo
        else:
            self.cola.sig = nuevo
            self.cola = nuevo
        self._tam += 1

    def eliminar_por_clave(self, clave, obtener_clave):
        """Elimina el primer nodo cuyo obtener_clave(valor) == clave. O(n)."""
        anterior = None
        actual = self.cabeza
        while actual is not None:
            if obtener_clave(actual.valor) == clave:
                if anterior is None:
                    self.cabeza = actual.sig
                    if self.cabeza is None:
                        self.cola = None
                else:
                    anterior.sig = actual.sig
                    if actual.sig is None:
                        self.cola = anterior
                self._tam -= 1
                return True
            anterior = actual
            actual = actual.sig
        return False

    def eliminar_primero(self):
        """Elimina y devuelve el primer valor de la lista. O(1)."""
        if self.cabeza is None:
            return None
        valor = self.cabeza.valor
        self.cabeza = self.cabeza.sig
        if self.cabeza is None:
            self.cola = None
        self._tam -= 1
        return valor    

    def recorrer(self):
        actual = self.cabeza
        while actual is not None:
            yield actual.valor
            actual = actual.sig


class NodoCola:
    __slots__ = ("valor", "sig")
    def __init__(self, valor):
        self.valor = valor
        self.sig = None


class Cola:
    """Cola FIFO con nodos enlazados. enqueue O(1), dequeue O(1)."""
    def __init__(self):
        self.frente = None
        self.fondo = None
        self._tam = 0

    def __len__(self):
        return self._tam

    def esta_vacia(self):
        return self.frente is None

    def encolar(self, valor):
        nuevo = NodoCola(valor)
        if self.fondo is None:
            self.frente = self.fondo = nuevo
        else:
            self.fondo.sig = nuevo
            self.fondo = nuevo
        self._tam += 1

    def desencolar(self):
        if self.frente is None:
            return None
        valor = self.frente.valor
        self.frente = self.frente.sig
        if self.frente is None:
            self.fondo = None
        self._tam -= 1
        return valor

    def mirar_frente(self):
        return None if self.frente is None else self.frente.valor

    def eliminar_por_clave(self, clave, obtener_clave):
        """O(n). Necesario para retirar solicitudes canceladas de la cola."""
        # Reconstrucción in-place conservando orden
        anterior = None
        actual = self.frente
        eliminado = False
        while actual is not None:
            if obtener_clave(actual.valor) == clave:
                if anterior is None:
                    self.frente = actual.sig
                    if self.frente is None:
                        self.fondo = None
                else:
                    anterior.sig = actual.sig
                    if actual.sig is None:
                        self.fondo = anterior
                self._tam -= 1
                eliminado = True
                break  # solo un nodo por id
            anterior = actual
            actual = actual.sig
        return eliminado

    def recorrer(self):
        actual = self.frente
        while actual is not None:
            yield actual.valor
            actual = actual.sig


class NodoPila:
    __slots__ = ("valor", "sig")
    def __init__(self, valor):
        self.valor = valor
        self.sig = None


class Pila:
    """Pila LIFO. push/pop O(1)."""
    def __init__(self):
        self.tope = None
        self._tam = 0

    def __len__(self):
        return self._tam

    def apilar(self, valor):
        nuevo = NodoPila(valor)
        nuevo.sig = self.tope
        self.tope = nuevo
        self._tam += 1

    def desapilar(self):
        if self.tope is None:
            return None
        valor = self.tope.valor
        self.tope = self.tope.sig
        self._tam -= 1
        return valor

    def mirar_tope(self):
        return None if self.tope is None else self.tope.valor

    def recorrer(self):
        actual = self.tope
        while actual is not None:
            yield actual.valor
            actual = actual.sig