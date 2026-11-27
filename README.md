## División del trabajo del equipo

Proyecto: **Sistema de gestión de solicitudes de soporte técnico universitario**

---

## 1. Arquitectura acordada (base para que todos trabajen en paralelo)

Antes de repartir el trabajo, el equipo fija este diseño. Es una propuesta que se puede ajustar en la primera reunión, pero debe quedar cerrada antes de empezar a programar.

| Necesidad | Estructura | Por qué | Complejidad |
|---|---|---|---|
| Registrar y consultar por ID, detectar duplicados | **Árbol rojinegro** (clave = ID) | Búsqueda e inserción garantizadas en O(log n) aun con IDs ordenados | Insertar/buscar: O(log n) |
| Listar ordenado por ID | Recorrido **inorden** del árbol | Ya sale ordenado, sin usar sort | O(n) |
| Siguiente solicitud pendiente (política FIFO) | **Cola** con lista enlazada (cabeza y cola) | Orden de llegada = encolar al final, atender del frente | Encolar/desencolar: O(1) |
| Cancelar una solicitud pendiente que está en la cola | **Eliminación perezosa**: se cambia el estado y la cola la descarta al llegar al frente | Evita recorrer la cola | Cancelar: O(log n); desencolar: O(1) amortizado |
| Historial de cambios de estado de cada solicitud | **Pila** (o lista enlazada) dentro de cada solicitud | Opcional, aporta trazabilidad | Apilar: O(1) |
| Resumen por estado | **Contadores** por estado, actualizados en cada transición | Evita recorrer todo | O(1) |
| Listar por estado | Recorrido inorden filtrando por estado | Simple y justificable | O(n) |

> Si el equipo prefiere un árbol binario de búsqueda simple en lugar del rojinegro, el reparto no cambia. Hay que justificar en el informe por qué el BST puede degenerar a O(n).

### Modelo de datos (`Solicitud`)

`id`, `fechaHoraRegistro`, `solicitante`, `tipo` (falla de equipo, conectividad, acceso a plataformas, software), `descripcion`, `estado` (PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA). Atributos extra opcionales: `prioridad`, `fechaCierre`.

### Transiciones válidas de estado

```
PENDIENTE   -> EN_ATENCION | CANCELADA
EN_ATENCION -> RESUELTA    | CANCELADA
RESUELTA    -> (ninguna)
CANCELADA   -> (ninguna)
```

### Contrato entre módulos (interfaces)

Cada persona programa contra estas firmas, aunque los demás módulos aún no existan (se pueden usar stubs).

```
// Persona 1 (Árbol)
insertar(solicitud) -> bool            // false si el ID ya existe
buscar(id) -> Solicitud | null
recorridoInorden() -> lista de Solicitud
tamaño() -> int

// Persona 2 (Cola + estados)
encolar(id)
desencolarSiguienteValida(buscar) -> Solicitud | null   // salta las que ya no están PENDIENTES
esTransicionValida(estadoActual, estadoNuevo) -> bool
cambiarEstado(solicitud, estadoNuevo) -> resultado/error

// Persona 3 (Servicio)
registrar(...), consultar(id), cambiarEstado(id, nuevo), cancelar(id),
atenderSiguiente(), listarPorEstado(estado), listarOrdenado(criterio), resumen()

// Persona 4 (Interfaz)
menú de consola + carga de CSV + (opcional) guardado
```

### Estructura de carpetas sugerida

```
/src
  Solicitud           (Persona 3)
  ArbolRojinegro      (Persona 1)
  ColaEnlazada        (Persona 2)
  Estados / Pila      (Persona 2)
  SistemaSoporte      (Persona 3)
  Main / Menu         (Persona 4)
  CsvIO               (Persona 4)
/tests                (Persona 4, con aportes de todos)
/data                 (Persona 4)
README.md
informe.pdf
```

---

## 2. Reparto por persona

El reparto busca equilibrar la dificultad: la persona con el módulo más difícil (árbol) no carga con otras tareas grandes, y quienes tienen módulos más ligeros asumen más integración, pruebas y documentación.

### Persona 1: Árbol rojinegro (estructura de datos principal)

**Código**
- Implementar el nodo (clave, color, hijos, padre, referencia a la solicitud).
- `insertar` con rotaciones izquierda/derecha y rebalanceo por colores.
- `buscar` por ID y detección de ID duplicado.
- `recorridoInorden` (listado ordenado por ID sin usar funciones de ordenamiento).
- `tamaño`.
- Pruebas unitarias del árbol: inserción ordenada, inversa, aleatoria, duplicados, árbol vacío, un solo nodo, verificación de las propiedades rojinegras.

**Informe**
- Justificación del árbol frente a lista, pila, cola y BST simple.
- Explicación del funcionamiento (casos de inserción y rotaciones).
- Complejidad de registro, consulta y listado ordenado, con conteo de operaciones (altura ≤ 2·log₂(n+1)).
- Análisis de memoria del árbol (un nodo por solicitud, punteros y bit de color).

### Persona 2: Cola enlazada, política de atención y estados
## perez
**Código**
- Lista enlazada con punteros a cabeza y cola.
- Cola: `encolar`, `desencolar`, `estaVacia`, `frente`.
- Política de selección: orden de llegada (FIFO). Al desencolar, descartar las solicitudes que ya no estén en PENDIENTE (canceladas) y devolver la primera válida.
- Máquina de estados: tabla de transiciones válidas y mensajes de error ante transiciones no permitidas.
- (Opcional) Pila con el historial de estados de cada solicitud.
- Pruebas unitarias: cola vacía, un elemento, varios, cancelación en medio, transiciones válidas e inválidas, solicitud ya cerrada.

**Informe**
- Justificación de la cola (y por qué no un árbol o una pila para esta política).
- Explicación de la eliminación perezosa y de la política elegida.
- Complejidad de "seleccionar la siguiente solicitud" y de las transiciones.
- Análisis de memoria de la cola y de la pila.

### Persona 3: Modelo de datos y lógica del sistema (integración)

**Código**
- Clase `Solicitud` con validaciones de campos.
- Clase `SistemaSoporte` que conecta árbol, cola y contadores.
- Operaciones: registrar (validar ID único), consultar por ID, cambiar estado, cancelar (solo si no está resuelta), atender siguiente.
- Listados por estado y en orden por ID (y por fecha de registro, si el equipo lo decide).
- Resumen: total y cantidad por estado, con contadores actualizados en cada transición.
- Manejo de errores: ID inexistente, ID duplicado, solicitud cerrada, operación no permitida.

**Informe**
- Descripción del problema y de los requerimientos implementados.
- Diseño general: componentes, relación entre estructuras y representación de los datos.
- Complejidad de registro, consulta, cancelación y listados por estado (con la justificación del filtrado O(n)).
- Descripción del flujo de cada operación del sistema.

### Persona 4: Interfaz, datos de entrada, pruebas y documentación

**Código**
- Menú de consola con todas las operaciones, validación de entradas del usuario y mensajes claros.
- Carga desde archivo CSV (formato documentado, con manejo de líneas mal formadas).
- Opcional: guardado/carga de persistencia (valor agregado según el enunciado).
- Archivos de datos de prueba (casos normales, límite y de error).
- Pruebas de integración de extremo a extremo: simular un día de operación con varias operaciones consecutivas.
- Script o instrucciones para ejecutar todas las pruebas.
- **README**: instalación/compilación, versión del lenguaje, dependencias, formato de entrada y ejemplos de ejecución.

**Informe**
- Sección de pruebas: casos normales, límite y de error, datos de prueba y evidencias (capturas o salidas).
- Declaración de uso de IA (consolidando lo que reporte cada integrante).
- Conclusiones: cumplimiento, ventajas, limitaciones y posibles mejoras.
- Integración final, revisión de formato y exportación del PDF.

---

## 3. Resumen de carga

| | Código | Informe | Pruebas |
|---|---|---|---|
| P1 | Alta (árbol rojinegro) | Estructura principal y complejidad | Unitarias del árbol |
| P2 | Media (cola, estados, pila) | Cola, política y estados | Unitarias de cola/estados |
| P3 | Media-alta (lógica e integración) | Diseño general y operaciones | Integración parcial |
| P4 | Media (menú, CSV, persistencia) | Pruebas, conclusiones, ensamblaje | Integración y datos de prueba |

---

## 4. Cronograma sugerido (26 nov – 22 dic de 2026)

| Fechas | Objetivo | Responsables |
|---|---|---|
| 26 nov – 2 dic | Fijar arquitectura, interfaces, lenguaje y repositorio. Cada quien prepara los stubs de su módulo. | Todos |
| 3 – 9 dic | Implementar cada módulo con sus pruebas unitarias. | Cada persona |
| 10 – 16 dic | Integrar módulos, pruebas de integración, corregir errores. Cada quien redacta su parte del informe. | Todos |
| 17 – 20 dic | Ensamblar y revisar el informe, README, datos de prueba. | P4 con revisión de todos |
| 20 – 21 dic | **Ensayo de sustentación**: cada integrante explica y traza módulos que no escribió. | Todos |
| **22 dic** | **Entrega final y sustentación** | Todos |

---

## 5. Reglas del equipo

1. **Todos deben poder explicar toda la solución.** La nota final es nota grupal × nota individual, y el profesor puede pedir que cualquier integrante explique, trace a mano, modifique o corrija una operación de cualquier módulo. Repartir el código no exime de entender el resto.
2. **Revisión cruzada.** Cada módulo lo revisa otra persona: P1 revisa a P2, P2 a P3, P3 a P4 y P4 a P1. El revisor debe poder explicar el código en voz alta.
3. **Uso de IA.** Está permitido para aclarar conceptos, comparar diseños, entender errores, orientar la depuración de código propio y proponer casos de prueba. No se permite generar la solución completa ni las estructuras centrales, ni copiar bloques sustanciales sin elaborarlos y entenderlos. Cada integrante anota **herramienta, propósito y qué aportes revisó, modificó o descartó**, y P4 lo consolida en el informe.
4. **Sin bibliotecas que reemplacen el trabajo evaluado.** No usar colecciones del lenguaje (listas, colas, mapas, árboles) como estructura central, ni funciones de ordenamiento, búsqueda o indexación. Cualquier herramienta auxiliar permitida (fechas, E/S, pruebas) se declara.
5. **Control de versiones.** Un repositorio con una rama por persona, *pull requests* revisados por la persona asignada y commits con el nombre del autor, de modo que quede evidencia del aporte de cada uno.
6. **Análisis de complejidad.** No basta con escribir O(·). Cada análisis debe identificar el tamaño de entrada (n = número de solicitudes), contar operaciones y justificar la notación asintótica.

---

## 6. Checklist de entrega

- [ ] Informe final en PDF (descripción, justificación de estructuras, diseño, funcionamiento, complejidad, memoria, pruebas, conclusiones, declaración de IA).
- [ ] Código fuente completo y organizado.
- [ ] README con instalación/compilación, ejecución, versión del lenguaje, dependencias y formato de entrada.
- [ ] Archivos de datos de prueba.
- [ ] Todas las estructuras centrales implementadas a mano.
- [ ] Cada integrante puede explicar y trazar cualquier módulo.