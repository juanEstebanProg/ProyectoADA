# Sistema de gestión de solicitudes de soporte técnico universitario

Proyecto de Análisis y Diseño de Algoritmos I (Univalle, sede Tuluá), período ago–dic 2026.

## Requisitos
- Python 3.10 o superior (probado con 3.13). Solo librería estándar, sin dependencias.

## Ejecución
```
python main.py          # menú de consola
python main.py --demo   # demo no interactiva (carga datos_prueba.csv)
python -m unittest discover -s tests -v   # pruebas
```

## Estructuras (implementadas a mano en `estructuras.py`)
| Estructura | Uso |
|---|---|
| Árbol binario de búsqueda | índice por id: consulta, duplicados, listados ordenados (inorden) |
| Cola (nodos enlazados) | política de atención FIFO (orden de llegada) |
| Lista enlazada | solicitudes por estado (listados y resumen) |
| Pila | historial de cambios de estado de cada solicitud |

Librerías usadas, solo auxiliares: `datetime` (fechas), `csv` (lectura), `sys`, `unittest`.
También hay `dict`/`set`/`tuple` de Python para constantes (tabla de transiciones, 4 listas por estado).

## Estados y transiciones válidas
```
PENDIENTE   -> EN_ATENCION | CANCELADA
EN_ATENCION -> RESUELTA    | CANCELADA
RESUELTA / CANCELADA -> (ninguna)
```
Tipos válidos: EQUIPO, CONECTIVIDAD, PLATAFORMA, SOFTWARE, OTRO.

## Formato del CSV de entrada
Codificación UTF-8, una solicitud por línea, columnas:
```
id_forzado,solicitante,tipo,descripcion,fecha_iso
```
- `id_forzado`: entero positivo, o `0`/vacío para id automático.
- `tipo`: uno de los válidos (no distingue mayúsculas).
- `fecha_iso`: opcional, formato `2026-08-10T09:00:00`; si falta se usa la fecha actual.
- Se ignoran el encabezado y las líneas que empiezan con `#`.
- Una fila inválida (columnas faltantes, id duplicado o no numérico, tipo inválido, fecha mala, campos vacíos) se salta y se reporta con su número de línea; no aborta la carga.

## Archivos de datos
- `datos_prueba.csv`: 6 solicitudes normales.
- `datos_error.csv`: casos límite y de error (se esperan 4 cargadas y 8 errores).

## Estructura del repo
```
main.py          menú de consola y carga CSV
sistema.py       lógica de negocio (SistemaSoporte, Solicitud, estados)
estructuras.py   BST, lista enlazada, cola, pila
tests/           pruebas unitarias
```
