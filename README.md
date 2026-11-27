## División del trabajo del equipo (3 integrantes)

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
// Persona 1 (Árbol + modelo)
insertar(solicitud) -> bool            // false si el ID ya existe
buscar(id) -> Solicitud | null
recorridoInorden() -> lista de Solicitud
tamaño() -> int

// Persona 2 (Cola + estados + operaciones de atención)
encolar(id)
desencolarSiguienteValida(buscar) -> Solicitud | null   // salta las que ya no están PENDIENTES
esTransicionValida(estadoActual, estadoNuevo) -> bool
cambiarEstado(solicitud, estadoNuevo) -> resultado/error
cancelar(solicitud) -> resultado/error
atenderSiguiente() -> Solicitud | error
resumen() -> total y cantidad por estado

// Persona 3 (Fachada del sistema + interfaz)
registrar(...), consultar(id), listarPorEstado(estado), listarOrdenado(criterio)
menú de consola + carga de CSV + (opcional) guardado
```

### Estructura de carpetas sugerida

```
/src
  Solicitud           (Persona 1)
  ArbolRojinegro      (Persona 1)
  ColaEnlazada        (Persona 2)
  Estados / Pila      (Persona 2)
  ServicioAtencion    (Persona 2)
  SistemaSoporte      (Persona 3)
  Main / Menu         (Persona 3)
  CsvIO               (Persona 3)
/tests                (cada quien sus pruebas unitarias; Persona 3 las de integración)
/data                 (Persona 3)
README.md
informe.pdf
```

---

## 2. Reparto por persona

El reparto equilibra la dificultad: la Persona 1 tiene el módulo más difícil (árbol), pero con poca integración; la Persona 2 tiene lógica de atención y estados; la Persona 3 tiene integración, interfaz, pruebas y documentación.

### Persona 1: Árbol rojinegro y modelo de datos

**Código**
- Clase `Solicitud` con sus campos y validaciones básicas.
- Nodo del árbol (clave, color, hijos, padre, referencia a la solicitud).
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

### Persona 2: Cola, estados y operaciones de atención
## perez
**Código**
- Lista enlazada con punteros a cabeza y cola.
- Cola: `encolar`, `desencolar`, `estaVacia`, `frente`.
- Política de selección: orden de llegada (FIFO). Al desencolar, descartar las solicitudes que ya no estén en PENDIENTE (canceladas) y devolver la primera válida.
- Máquina de estados: tabla de transiciones válidas y mensajes de error ante transiciones no permitidas.
- Operaciones `cambiarEstado`, `cancelar` (solo si no está resuelta) y `atenderSiguiente`.
- Contadores por estado y `resumen` (total y cantidad por estado).
- (Opcional) Pila con el historial de estados de cada solicitud.
- Pruebas unitarias: cola vacía, un elemento, varios, cancelación en medio, transiciones válidas e inválidas, solicitud ya cerrada, contadores consistentes.

**Informe**
- Justificación de la cola (y por qué no un árbol o una pila para esta política).
- Explicación de la eliminación perezosa y de la política elegida.
- Complejidad de "seleccionar la siguiente solicitud", cancelación, transiciones y resumen.
- Análisis de memoria de la cola, la pila y los contadores.

### Persona 3: Fachada del sistema, interfaz, datos, pruebas y documentación

**Código**
- Clase `SistemaSoporte` que conecta el árbol (P1) con el servicio de atención (P2).
- Operaciones: registrar (validar ID único y encolar), consultar por ID, y delegar en P2 cambiar estado, cancelar y atender siguiente.
- Listados por estado y en orden por ID (y por fecha de registro, si el equipo lo decide).
- Manejo de errores: ID inexistente, ID duplicado, solicitud cerrada, operación no permitida.
- Menú de consola con todas las operaciones y validación de entradas.
- Carga desde archivo CSV (formato documentado, con manejo de líneas mal formadas).
- Opcional: guardado/carga de persistencia (valor agregado según el enunciado).
- Archivos de datos de prueba (casos normales, límite y de error).
- Pruebas de integración de extremo a extremo: simular un día de operación con varias operaciones consecutivas.
- **README**: instalación/compilación, versión del lenguaje, dependencias, formato de entrada y ejemplos de ejecución.

**Informe**
- Descripción del problema y de los requerimientos implementados.
- Diseño general: componentes, relación entre estructuras y representación de los datos.
- Complejidad de registro, consulta y listados por estado (con la justificación del filtrado O(n)).
- Sección de pruebas: casos normales, límite y de error, datos de prueba y evidencias (capturas o salidas).
- Declaración de uso de IA (consolidando lo que reporte cada integrante).
- Conclusiones: cumplimiento, ventajas, limitaciones y posibles mejoras.
- Integración final, revisión de formato y exportación del PDF.

---

## 3. Resumen de carga

| | Código | Informe | Pruebas |
|---|---|---|---|
| P1 | Alta (árbol rojinegro + modelo) | Estructura principal y complejidad | Unitarias del árbol |
| P2 | Media-alta (cola, estados, atención, pila) | Cola, política, estados y resumen | Unitarias de cola/estados |
| P3 | Media-alta (fachada, menú, CSV, persistencia) | Diseño general, pruebas, conclusiones, ensamblaje | Integración y datos de prueba |

---

## 4. Cronograma sugerido (26 nov – 22 dic de 2026)

| Fechas | Objetivo | Responsables |
|---|---|---|
| 26 nov – 2 dic | Fijar arquitectura, interfaces, lenguaje y repositorio. Cada quien prepara los stubs de su módulo. | Todos |
| 3 – 9 dic | Implementar cada módulo con sus pruebas unitarias. | Cada persona |
| 10 – 16 dic | Integrar módulos, pruebas de integración, corregir errores. Cada quien redacta su parte del informe. | Todos |
| 17 – 20 dic | Ensamblar y revisar el informe, README, datos de prueba. | P3 con revisión de todos |
| 20 – 21 dic | **Ensayo de sustentación**: cada integrante explica y traza módulos que no escribió. | Todos |
| **22 dic** | **Entrega final y sustentación** | Todos |

---

## 5. Quién puede empezar sin depender de nadie

- **Persona 2:** no depende de nadie. La cola solo guarda IDs y la máquina de estados solo necesita los nombres de los cuatro estados.
- **Persona 1:** casi independiente. Puede empezar con la clave (ID) y un valor genérico en el nodo, y conectar `Solicitud` al terminar.
- **Persona 3:** depende de las otras dos para integrar. Puede arrancar con el formato del CSV, los datos de prueba, el esqueleto del menú y stubs de las funciones de P1 y P2.

Para que nadie quede bloqueado, en la primera reunión acuerden los campos de `Solicitud`, los nombres de los estados y las firmas del contrato de interfaces.

---

## 6. Reglas del equipo

1. **Todos deben poder explicar toda la solución.** La nota final es nota grupal × nota individual, y el profesor puede pedir que cualquier integrante explique, trace a mano, modifique o corrija una operación de cualquier módulo. Repartir el código no exime de entender el resto.
2. **Revisión cruzada.** Cada módulo lo revisa otra persona: P1 revisa a P2, P2 revisa a P3 y P3 revisa a P1. El revisor debe poder explicar el código en voz alta.
3. **Uso de IA.** Está permitido para aclarar conceptos, comparar diseños, entender errores, orientar la depuración de código propio y proponer casos de prueba. No se permite generar la solución completa ni las estructuras centrales, ni copiar bloques sustanciales sin elaborarlos y entenderlos. Cada integrante anota **herramienta, propósito y qué aportes revisó, modificó o descartó**, y P3 lo consolida en el informe.
4. **Sin bibliotecas que reemplacen el trabajo evaluado.** No usar colecciones del lenguaje (listas, colas, mapas, árboles) como estructura central, ni funciones de ordenamiento, búsqueda o indexación. Cualquier herramienta auxiliar permitida (fechas, E/S, pruebas) se declara.
5. **Control de versiones.** Un repositorio con una rama por persona, *pull requests* revisados por la persona asignada y commits con el nombre del autor, de modo que quede evidencia del aporte de cada uno.
6. **Análisis de complejidad.** No basta con escribir O(·). Cada análisis debe identificar el tamaño de entrada (n = número de solicitudes), contar operaciones y justificar la notación asintótica.

---

## 7. Checklist de entrega

- [ ] Informe final en PDF (descripción, justificación de estructuras, diseño, funcionamiento, complejidad, memoria, pruebas, conclusiones, declaración de IA).
- [ ] Código fuente completo y organizado.
- [ ] README con instalación/compilación, ejecución, versión del lenguaje, dependencias y formato de entrada.
- [ ] Archivos de datos de prueba.
- [ ] Todas las estructuras centrales implementadas a mano.
- [ ] Cada integrante puede explicar y trazar cualquier módulo.