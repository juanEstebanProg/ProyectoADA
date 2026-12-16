# main.py
import sys
import csv
from datetime import datetime
from sistema import (
    SistemaSoporte, PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA
)


def _leer_int(msg):
    try:
        return int(input(msg).strip())
    except ValueError:
        print("  [!] Debe ingresar un número entero.")
        return None


def _imprimir_solicitud(s):
    print(f"  ID={s.id:<4} | {s.estado:<11} | {s.fecha_hora.strftime('%Y-%m-%d %H:%M:%S')} "
          f"| {s.tipo:<13} | {s.solicitante:<20} | {s.descripcion}")


def menu():
    sis = SistemaSoporte()
    while True:
        print("\n===== GESTIÓN DE SOPORTE TÉCNICO =====")
        print("1. Registrar solicitud")
        print("2. Consultar solicitud por ID")
        print("3. Cambiar estado")
        print("4. Cancelar solicitud")
        print("5. Atender siguiente pendiente (FIFO)")
        print("6. Listar por estado")
        print("7. Listar ordenado por ID (asc)")
        print("8. Listar ordenado por ID (desc)")
        print("9. Listar ordenado por fecha")
        print("10. Resumen")
        print("11. Ver historial de una solicitud")
        print("12. Cargar solicitudes desde CSV")
        print("0. Salir")
        op = input("Opción: ").strip()

        try:
            if op == "1":
                sol = input("Solicitante: ").strip()
                tipo = input("Tipo (EQUIPO/CONECTIVIDAD/PLATAFORMA/SOFTWARE/OTRO): ").strip().upper()
                desc = input("Descripción: ").strip()
                s = sis.registrar(sol, tipo, desc)
                print(f"  [OK] Registrada con ID {s.id}")

            elif op == "2":
                id_ = _leer_int("ID: ")
                if id_ is None: continue
                s = sis.consultar(id_)
                if s is None:
                    print("  [!] No existe.")
                else:
                    _imprimir_solicitud(s)

            elif op == "3":
                id_ = _leer_int("ID: ")
                if id_ is None: continue
                print("  Estados: PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA")
                est = input("Nuevo estado: ").strip().upper()
                s = sis.cambiar_estado(id_, est)
                print(f"  [OK] {s.id} -> {s.estado}")

            elif op == "4":
                id_ = _leer_int("ID a cancelar: ")
                if id_ is None: continue
                s = sis.cancelar(id_)
                print(f"  [OK] {s.id} cancelada")

            elif op == "5":
                s = sis.siguiente_pendiente()
                if s is None:
                    print("  [!] No hay solicitudes pendientes en cola.")
                else:
                    print("  [OK] Atendiendo:")
                    _imprimir_solicitud(s)

            elif op == "6":
                est = input("Estado (PENDIENTE/EN_ATENCION/RESUELTA/CANCELADA): ").strip().upper()
                lst = sis.listar_por_estado(est)
                if not lst:
                    print("  (vacío)")
                else:
                    print(f"  {len(lst)} solicitud(es):")
                    for s in lst:
                        _imprimir_solicitud(s)

            elif op == "7":
                for s in sis.listar_ordenado_por_id(False):
                    _imprimir_solicitud(s)

            elif op == "8":
                for s in sis.listar_ordenado_por_id(True):
                    _imprimir_solicitud(s)

            elif op == "9":
                for s in sis.listar_ordenado_por_fecha():
                    _imprimir_solicitud(s)

            elif op == "10":
                r = sis.resumen()
                print(f"  Total registradas: {r['total_registradas']}")
                print(f"  En índice (BST):   {r['en_indice']}")
                print(f"  En cola pendientes:{r['en_cola_pendientes']}")
                for e, c in r["por_estado"].items():
                    print(f"    {e:<12}: {c}")

            elif op == "11":
                id_ = _leer_int("ID: ")
                if id_ is None: continue
                for ev, est in sis.historial_solicitud(id_):
                    print(f"  - {ev}  ({est})")

            elif op == "12":
                ruta = input("Ruta CSV (ej. datos_prueba.csv): ").strip()
                n, errs = cargar_csv(sis, ruta)
                print(f"  [OK] {n} solicitud(es) cargadas.")
                for nl, msg in errs:
                    print(f"  [!] línea {nl}: {msg}")

            elif op == "0":
                print("Hasta luego.")
                return
            else:
                print("  [!] Opción inválida.")
        except Exception as e:
            print(f"  [!] Error: {e}")


def cargar_csv(sis, ruta):
    """Formato: id_forzado(0=auto),solicitante,tipo,descripcion,fecha_iso
    Líneas con # y el encabezado se ignoran. Una fila mala no aborta la carga:
    se salta y se reporta. Devuelve (cargadas, errores) con errores = [(linea, msg)]."""
    n = 0
    errs = []
    with open(ruta, newline="", encoding="utf-8") as f:
        for nl, fila in enumerate(csv.reader(f), start=1):
            if not fila or fila[0].startswith("#"):
                continue
            if fila[0].strip().lower() == "id_forzado":
                continue
            try:
                if len(fila) < 4:
                    raise ValueError("faltan columnas (mínimo 4)")
                ids = fila[0].strip()
                idf = None if ids in ("", "0") else int(ids)
                fecha = None
                if len(fila) > 4 and fila[4].strip():
                    try:
                        fecha = datetime.fromisoformat(fila[4].strip())
                    except ValueError:
                        raise ValueError(f"fecha inválida: {fila[4].strip()}")
                sis.registrar(fila[1].strip(), fila[2].strip().upper(),
                              fila[3].strip(), id_forzado=idf, fecha_hora=fecha)
                n += 1
            except ValueError as e:
                errs.append((nl, str(e)))
    return n, errs


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        # Demostración no interactiva con datos de prueba
        sis = SistemaSoporte()
        n, errs = cargar_csv(sis, "datos_prueba.csv")
        print(f"Cargadas {n} solicitudes ({len(errs)} con error).")
        print("Resumen:", sis.resumen())
        print("\nAtender 3 pendientes (FIFO):")
        for _ in range(3):
            s = sis.siguiente_pendiente()
            if s:
                print("  ->", s)
        print("\nListado por estado EN_ATENCION:")
        for s in sis.listar_por_estado(EN_ATENCION):
            print("  ", s)
        print("\nListado ordenado por ID:")
        for s in sis.listar_ordenado_por_id():
            print("  ", s)
    elif len(sys.argv) > 1 and sys.argv[1] == "--demo-error":
        sis = SistemaSoporte()
        n, errs = cargar_csv(sis, "datos_error.csv")
        print(f"Cargadas {n} solicitud(es), {len(errs)} error(es) reportado(s):")
        for nl, msg in errs:
            print(f"  línea {nl}: {msg}")
        print("Resumen:", sis.resumen())
    else:
        menu()