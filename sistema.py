# sistema.py
from datetime import datetime
from estructuras import (
    ArbolBST, ListaEnlazada, Cola, Pila
)

PENDIENTE = "PENDIENTE"
EN_ATENCION = "EN_ATENCION"
RESUELTA = "RESUELTA"
CANCELADA = "CANCELADA"

TRANSICIONES_VALIDAS = {
    PENDIENTE:   {EN_ATENCION, CANCELADA},
    EN_ATENCION: {RESUELTA, CANCELADA},
    RESUELTA:    set(),
    CANCELADA:   set(),
}

TIPOS_VALIDOS = ("EQUIPO", "CONECTIVIDAD", "PLATAFORMA", "SOFTWARE", "OTRO")


class Solicitud:
    __slots__ = (
        "id", "fecha_hora", "solicitante", "tipo",
        "descripcion", "estado", "historial"
    )

    def __init__(self, id_, solicitante, tipo, descripcion, fecha_hora=None):
        self.id = id_
        self.fecha_hora = fecha_hora or datetime.now()
        self.solicitante = solicitante
        self.tipo = tipo
        self.descripcion = descripcion
        self.estado = PENDIENTE
        self.historial = Pila()  # Pila de cambios de estado (valor agregado)

    def __repr__(self):
        return (f"Solicitud(id={self.id}, estado={self.estado}, "
                f"solicitante='{self.solicitante}', tipo={self.tipo})")


class SistemaSoporte:
    def __init__(self):
        # Índice por id (BST): consulta rápida, recorridos ordenados
        self.por_id = ArbolBST()
        # Cola FIFO de ids pendientes (política: orden de llegada)
        self.cola_pendientes = Cola()
        # Listas por estado para consultas y resúmenes rápidos
        self.por_estado = {
            PENDIENTE:   ListaEnlazada(),
            EN_ATENCION: ListaEnlazada(),
            RESUELTA:    ListaEnlazada(),
            CANCELADA:   ListaEnlazada(),
        }
        # Contadores
        self._siguiente_id = 1
        self.total_registradas = 0

    # ---------- helpers ----------
    def _obtener_id(self, s):
        return s.id

    def _registrar_en_estado(self, solicitud):
        self.por_estado[solicitud.estado].insertar_al_final(solicitud)

    def _retirar_de_estado(self, solicitud, estado_anterior):
        self.por_estado[estado_anterior].eliminar_por_clave(solicitud.id, self._obtener_id)

    # ---------- operaciones principales ----------
    def generar_id(self):
        """Genera un id único incremental. O(1) amortizado."""
        # Verificación de duplicado explícita (defensa en profundidad)
        while self.por_id.existe(self._siguiente_id):
            self._siguiente_id += 1
        id_ = self._siguiente_id
        self._siguiente_id += 1
        return id_

    def registrar(self, solicitante, tipo, descripcion,
                  id_forzado=None, fecha_hora=None):
        """Registra una nueva solicitud.
        - Valida tipo.
        - Valida id (si forzado, no duplicado).
        - Inserta en BST y en la lista de PENDIENTE y en la cola FIFO.
        Complejidad: O(h) del BST (h = altura) + O(1) (cola y lista).
        Con ids crecientes el BST queda degenerado: h = n, o sea O(n) peor caso.
        """
        if tipo not in TIPOS_VALIDOS:
            raise ValueError(f"Tipo inválido: {tipo}. Válidos: {', '.join(TIPOS_VALIDOS)}")
        if not solicitante or not solicitante.strip():
            raise ValueError("Solicitante vacío")
        if not descripcion or not descripcion.strip():
            raise ValueError("Descripción vacía")

        if id_forzado is None:
            id_ = self.generar_id()
        else:
            if not isinstance(id_forzado, int) or id_forzado <= 0:
                raise ValueError("El id debe ser entero positivo")
            if self.por_id.existe(id_forzado):
                raise ValueError(f"Id duplicado: {id_forzado}")
            id_ = id_forzado
            if id_ >= self._siguiente_id:
                self._siguiente_id = id_ + 1

        sol = Solicitud(id_, solicitante, tipo, descripcion, fecha_hora)
        ok = self.por_id.insertar(id_, sol)
        if not ok:  # no debería ocurrir tras la validación
            raise ValueError(f"Id duplicado (concurrente): {id_}")

        self._registrar_en_estado(sol)          # lista de PENDIENTE
        self.cola_pendientes.encolar(sol.id)    # cola FIFO
        self.total_registradas += 1
        sol.historial.apilar(("REGISTRO", sol.estado))
        return sol

    def consultar(self, id_):
        """Consulta por id. O(h): O(log n) si está balanceado, O(n) si degenera."""
        if not isinstance(id_, int):
            return None
        return self.por_id.buscar(id_)

    def cambiar_estado(self, id_, nuevo_estado):
        """Cambia el estado respetando transiciones válidas.
        O(h) (búsqueda) + O(n) (eliminación en lista y cola).
        """
        if nuevo_estado not in (PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA):
            raise ValueError(f"Estado inválido: {nuevo_estado}")
        sol = self.por_id.buscar(id_)
        if sol is None:
            raise ValueError(f"Solicitud inexistente: {id_}")

        actual = sol.estado
        if nuevo_estado == actual:
            raise ValueError(f"La solicitud ya está en estado {actual}")
        if nuevo_estado not in TRANSICIONES_VALIDAS[actual]:
            raise ValueError(
                f"Transición no permitida: {actual} -> {nuevo_estado}"
            )

        # Actualizar estructuras auxiliares según corresponda
        self._retirar_de_estado(sol, actual)
        if actual == PENDIENTE:
            # Si deja de estar pendiente, se retira de la cola FIFO
            self.cola_pendientes.eliminar_por_clave(sol.id, lambda v: v)
        sol.estado = nuevo_estado
        self._registrar_en_estado(sol)
        if nuevo_estado == PENDIENTE:
            # (no ocurre con transiciones actuales, pero mantenemos consistencia)
            self.cola_pendientes.encolar(sol.id)
        sol.historial.apilar((f"CAMBIO:{actual}->{nuevo_estado}", nuevo_estado))
        return sol

    def cancelar(self, id_):
        """Cancela una solicitud no resuelta ni cancelada. O(h)+O(n)."""
        sol = self.por_id.buscar(id_)
        if sol is None:
            raise ValueError(f"Solicitud inexistente: {id_}")
        if sol.estado == RESUELTA:
            raise ValueError("No se puede cancelar una solicitud RESUELTA")
        if sol.estado == CANCELADA:
            raise ValueError("La solicitud ya está CANCELADA")
        return self.cambiar_estado(id_, CANCELADA)

    def siguiente_pendiente(self):
        """Política FIFO (orden de llegada): desencola la primera solicitud
        PENDIENTE válida y la pasa a EN_ATENCION.
        O(1) (desencolar) + O(h) (búsqueda en BST) + O(1) (eliminar_primero
        en la lista PENDIENTE, porque FIFO garantiza que es el primero)
        """
        # Puede haber ids en la cola que ya no estén pendientes (por cancelación
        # previa); los descartamos.
        while not self.cola_pendientes.esta_vacia():
            id_ = self.cola_pendientes.desencolar()
            sol = self.por_id.buscar(id_)
            if sol is None:
                continue
            if sol.estado != PENDIENTE:
                continue
            # Transición a EN_ATENCION
            # FIFO garantiza que es el primer elemento de la lista PENDIENTE -> O(1)
            self.por_estado[PENDIENTE].eliminar_primero()
            sol.estado = EN_ATENCION
            self._registrar_en_estado(sol)
            sol.historial.apilar(("ATENCION_INICIADA", EN_ATENCION))
            return sol
        return None

    def listar_por_estado(self, estado):
        """Recorrido de la lista de ese estado. O(k) donde k = tamaño de esa lista."""
        if estado not in self.por_estado:
            raise ValueError(f"Estado inválido: {estado}")
        return list(self.por_estado[estado].recorrer())

    def listar_ordenado_por_id(self, descendente=False):
        """Recorrido inorden (o inverso) del BST. O(n)."""
        gen = self.por_id.inorden_reverso() if descendente else self.por_id.inorden()
        return [s for _, s in gen]

    def listar_ordenado_por_fecha(self):
        """Ordena por fecha usando el recorrido inorden como base y un
        algoritmo de ordenamiento propio (insertion sort) para no depender de
        sorted() en la parte evaluada. O(n^2) peor caso; aceptable para
        volúmenes moderados y didáctico. (Se justifica en el informe.)
        """
        elementos = [s for _, s in self.por_id.inorden()]
        # Insertion sort manual sobre fecha_hora
        for i in range(1, len(elementos)):
            clave = elementos[i]
            j = i - 1
            while j >= 0 and elementos[j].fecha_hora > clave.fecha_hora:
                elementos[j + 1] = elementos[j]
                j -= 1
            elementos[j + 1] = clave
        return elementos

    def resumen(self):
        """Resumen: total y conteo por estado. O(1)."""
        return {
            "total_registradas": self.total_registradas,
            "en_indice": len(self.por_id),
            "por_estado": {e: len(lst) for e, lst in self.por_estado.items()},
            "en_cola_pendientes": len(self.cola_pendientes),
        }

    def historial_solicitud(self, id_):
        """Devuelve el historial (pila) de una solicitud, del más reciente al más antiguo."""
        sol = self.por_id.buscar(id_)
        if sol is None:
            raise ValueError(f"Solicitud inexistente: {id_}")
        return list(sol.historial.recorrer())