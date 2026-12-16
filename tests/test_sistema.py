# pruebas: normales, limite y de error. correr desde la raiz: python -m unittest discover -s tests -v
import os, sys, unittest
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from estructuras import ArbolBST, Cola, Pila, ListaEnlazada
from sistema import SistemaSoporte, PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA
from main import cargar_csv

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def nuevo(n=3):
    s = SistemaSoporte()
    for i in range(n):
        s.registrar(f"U{i}", "EQUIPO", f"falla {i}", fecha_hora=datetime(2026, 8, 10, 9 + i))
    return s


class TestEstructuras(unittest.TestCase):
    def test_bst_vacio(self):
        a = ArbolBST()
        self.assertIsNone(a.buscar(1)); self.assertEqual(len(a), 0)
        self.assertEqual(list(a.inorden()), [])

    def test_bst_orden_y_duplicado(self):
        a = ArbolBST()
        for k in (5, 2, 8, 1, 9, 3):
            self.assertTrue(a.insertar(k, str(k)))
        self.assertFalse(a.insertar(5, "x"))
        self.assertEqual([k for k, _ in a.inorden()], [1, 2, 3, 5, 8, 9])
        self.assertEqual([k for k, _ in a.inorden_reverso()], [9, 8, 5, 3, 2, 1])

    def test_bst_eliminar(self):
        a = ArbolBST()
        for k in (5, 2, 8, 1, 3): a.insertar(k, k)
        a.eliminar(5); a.eliminar(99)
        self.assertEqual([k for k, _ in a.inorden()], [1, 2, 3, 8]); self.assertEqual(len(a), 4)

    def test_cola_fifo_y_vacia(self):
        c = Cola()
        self.assertIsNone(c.desencolar())
        for x in (1, 2, 3): c.encolar(x)
        self.assertEqual(c.desencolar(), 1)
        self.assertTrue(c.eliminar_por_clave(3, lambda v: v))
        self.assertEqual(c.desencolar(), 2); self.assertTrue(c.esta_vacia())
        c.encolar(7); self.assertEqual(c.mirar_frente(), 7)  # reusa tras vaciar

    def test_pila_lifo(self):
        p = Pila(); self.assertIsNone(p.desapilar())
        p.apilar(1); p.apilar(2)
        self.assertEqual(p.desapilar(), 2); self.assertEqual(p.mirar_tope(), 1)

    def test_lista_eliminar(self):
        l = ListaEnlazada()
        for x in (1, 2, 3): l.insertar_al_final(x)
        self.assertTrue(l.eliminar_por_clave(3, lambda v: v))   # cola
        self.assertTrue(l.eliminar_por_clave(1, lambda v: v))   # cabeza
        self.assertFalse(l.eliminar_por_clave(9, lambda v: v))
        l.insertar_al_final(4)
        self.assertEqual(list(l.recorrer()), [2, 4])


class TestSistema(unittest.TestCase):
    def test_registro_y_consulta(self):
        s = nuevo(3)
        self.assertEqual([x.id for x in s.listar_ordenado_por_id()], [1, 2, 3])
        self.assertEqual(s.consultar(2).solicitante, "U1")
        self.assertIsNone(s.consultar(99)); self.assertIsNone(s.consultar("a"))

    def test_registro_errores(self):
        s = nuevo(1)
        for args in [("", "EQUIPO", "d"), ("a", "XYZ", "d"), ("a", "EQUIPO", "  ")]:
            with self.assertRaises(ValueError): s.registrar(*args)
        with self.assertRaises(ValueError): s.registrar("a", "OTRO", "d", id_forzado=1)
        with self.assertRaises(ValueError): s.registrar("a", "OTRO", "d", id_forzado=0)
        self.assertEqual(s.resumen()["total_registradas"], 1)

    def test_id_forzado_no_choca_con_auto(self):
        s = SistemaSoporte(); s.registrar("a", "OTRO", "d", id_forzado=5)
        self.assertEqual(s.registrar("b", "OTRO", "d").id, 6)

    def test_fifo(self):
        s = nuevo(3)
        self.assertEqual([s.siguiente_pendiente().id for _ in range(3)], [1, 2, 3])
        self.assertIsNone(s.siguiente_pendiente())  # cola vacia

    def test_transiciones(self):
        s = nuevo(1)
        s.cambiar_estado(1, EN_ATENCION); s.cambiar_estado(1, RESUELTA)
        for nuevo_e in (PENDIENTE, EN_ATENCION, CANCELADA, RESUELTA):
            with self.assertRaises(ValueError): s.cambiar_estado(1, nuevo_e)
        with self.assertRaises(ValueError): s.cambiar_estado(1, "X")
        with self.assertRaises(ValueError): s.cambiar_estado(99, EN_ATENCION)

    def test_saltar_estado_invalido(self):
        s = nuevo(1)
        with self.assertRaises(ValueError): s.cambiar_estado(1, RESUELTA)  # PENDIENTE->RESUELTA

    def test_cancelar(self):
        s = nuevo(3)
        s.cancelar(2); s.siguiente_pendiente()  # id 1 pasa a atencion
        s.cancelar(1)
        with self.assertRaises(ValueError): s.cancelar(2)   # ya cancelada
        with self.assertRaises(ValueError): s.cancelar(99)
        s.cambiar_estado(3, EN_ATENCION); s.cambiar_estado(3, RESUELTA)
        with self.assertRaises(ValueError): s.cancelar(3)   # resuelta

    def test_cancelada_se_salta_en_fifo(self):
        s = nuevo(3); s.cancelar(1)
        self.assertEqual(s.siguiente_pendiente().id, 2)

    def test_resumen_consistente(self):
        s = nuevo(5)
        s.siguiente_pendiente(); s.cancelar(2); s.cambiar_estado(1, RESUELTA)
        r = s.resumen()
        self.assertEqual(r["total_registradas"], 5)
        self.assertEqual(sum(r["por_estado"].values()), 5)
        self.assertEqual(r["por_estado"], {PENDIENTE: 3, EN_ATENCION: 0, RESUELTA: 1, CANCELADA: 1})
        self.assertEqual(r["en_cola_pendientes"], 3)

    def test_listar_por_estado_y_orden(self):
        s = SistemaSoporte()
        s.registrar("a", "OTRO", "d", fecha_hora=datetime(2026, 8, 12))
        s.registrar("b", "OTRO", "d", fecha_hora=datetime(2026, 8, 10))
        s.registrar("c", "OTRO", "d", fecha_hora=datetime(2026, 8, 11))
        self.assertEqual([x.id for x in s.listar_ordenado_por_fecha()], [2, 3, 1])
        self.assertEqual([x.id for x in s.listar_ordenado_por_id(True)], [3, 2, 1])
        self.assertEqual(len(s.listar_por_estado(PENDIENTE)), 3)
        with self.assertRaises(ValueError): s.listar_por_estado("X")

    def test_vacio(self):
        s = SistemaSoporte()
        self.assertEqual(s.listar_ordenado_por_id(), []); self.assertEqual(s.listar_ordenado_por_fecha(), [])
        self.assertEqual(s.resumen()["total_registradas"], 0)

    def test_historial(self):
        s = nuevo(1); s.siguiente_pendiente(); s.cancelar(1)
        self.assertEqual(len(s.historial_solicitud(1)), 3)
        with self.assertRaises(ValueError): s.historial_solicitud(9)

    def test_carga_grande_ids_crecientes(self):
        s = SistemaSoporte()
        for i in range(2000): s.registrar("a", "OTRO", "d")
        self.assertEqual(s.consultar(2000).id, 2000); self.assertEqual(len(s.por_id), 2000)


class TestCSV(unittest.TestCase):
    def test_datos_normales(self):
        s = SistemaSoporte(); n, e = cargar_csv(s, os.path.join(RAIZ, "datos_prueba.csv"))
        self.assertEqual((n, e), (6, []))

    def test_datos_con_errores_no_abortan(self):
        s = SistemaSoporte(); n, e = cargar_csv(s, os.path.join(RAIZ, "datos_error.csv"))
        self.assertEqual(n, 4); self.assertEqual(len(e), 8)


if __name__ == "__main__":
    unittest.main()
