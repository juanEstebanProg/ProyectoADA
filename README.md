Registre solicitudes con ID único, fecha/hora, solicitante, tipo, descripción y estado.

Gestione estados con transiciones válidas: pendiente → en atención → resuelta, y pendiente → cancelada.

Permita consultar por ID, listar por estado, listar ordenado por ID/fecha.

Seleccione la "siguiente solicitud pendiente" según una política (ej. FIFO).

Muestre resumen (total y conteo por estado).

Implemente manualmente al menos una estructura del curso (pila, cola, lista enlazada, BST o rojinegro).

Incluya análisis de complejidad, pruebas y README.

Estructuras recomendadas para este problema: una cola (FIFO) para la política de atención + un BST (o lista enlazada) para búsqueda/ordenamiento por ID. Combinarlas justifica bien el diseño.

# Persona 1 — Núcleo de datos y estructuras base

Responsabilidades:

Definir la estructura Solicitud (struct/clase) con todos los campos: id, fechaHora, solicitante, tipo, descripcion, estado, y los atributos extra que el equipo justifique.

Implementar manualmente las estructuras centrales:

Cola (FIFO) para la política de atención de solicitudes pendientes.

BST (Árbol Binario de Búsqueda) para indexar solicitudes por ID (búsqueda e inserción ordenada).

Implementar las operaciones primitivas de cada estructura: enqueue/dequeue, insertar/buscar/recorrido inorden, eliminar (si aplica).

Documentar en el informe: justificación de por qué cola + BST y por qué no se eligieron pila ni lista enlazada simple (o sí, si aplica).

Análisis de complejidad de las operaciones de las estructuras (inserción, búsqueda, eliminación) en notación asintótica con justificación del conteo.

Entregables:

Archivo(s) de las estructuras (cola., bst.).

Sección del informe: "Análisis de requerimientos y justificación de estructuras" + "Análisis de complejidad de estructuras".

Pruebas unitarias de las estructuras (inserción, búsqueda, recorrido).

Lo que debe poder sustentar: cómo funciona internamente la cola y el BST, trazar a mano una inserción y una búsqueda, explicar por qué el BST es O(log n) promedio y O(n) en el peor caso.

# Persona 2 — Lógica de negocio y máquina de estados

Responsabilidades:

Implementar la máquina de estados de las solicitudes:

pendiente → en atención

en atención → resuelta

pendiente → cancelada

Rechazar transiciones inválidas (ej. resuelta → pendiente, cancelar una ya resuelta).

Implementar las operaciones de negocio:

registrarSolicitud (validar ID único, generar fecha/hora, insertar en cola y BST).

cambiarEstado(id, nuevoEstado) con validación de transición.

cancelarSolicitud(id) (solo si está pendiente).

seleccionarSiguientePendiente() (desencolar de la cola FIFO, marcar como "en atención").

Manejo de errores: ID inexistente, ID duplicado, operación no permitida según estado.

Análisis de complejidad de las operaciones de negocio (registro, cambio de estado, cancelación, selección de siguiente).

Entregables:

Archivo(s) de lógica de negocio (gestor.* o servicio.*).

Sección del informe: "Descripción del funcionamiento de las operaciones y algoritmos implementados" + "Análisis de complejidad de operaciones de negocio".

Casos de prueba de transiciones válidas e inválidas.

Lo que debe poder sustentar: la tabla de transiciones de estado, qué pasa si se intenta cancelar una solicitud resuelta, y por qué la selección de la siguiente pendiente es O(1) con la cola (vs. O(n) si se recorriera una lista).

-----
# Persona 3 — Interfaz de consola, consultas y listados

## perez

Responsabilidades:

Implementar el menú de consola con todas las opciones (registrar, cambiar estado, cancelar, consultar por ID, listar por estado, listar ordenado, resumen, salir).

Implementar las consultas y listados:

consultarPorId(id) → usa el BST (búsqueda O(log n)).

listarPorEstado(estado) → recorre el BST y filtra.

listarOrdenadoPorId() → recorrido inorden del BST (ya sale ordenado).

listarOrdenadoPorFecha() → recorrido con ordenamiento manual (sin librerías de sort) o inserción en lista auxiliar ordenada.

mostrarResumen() → total + conteo por estado.

Documentar el formato de entrada (menú, CSV o ambos) en el README.

Manejo de entrada inválida del usuario (texto donde se espera número, etc.).

Análisis de complejidad de consultas y listados.

Entregables:

Archivo(s) de interfaz (menu., vista.).

Sección del informe: "Formato de entrada documentado" + "Análisis de complejidad de consultas y listados".

Pruebas de casos límite (listar estado vacío, consultar ID inexistente).

Lo que debe poder sustentar: por qué el recorrido inorden del BST entrega los IDs ordenados, cómo se implementó el ordenamiento por fecha sin librerías, y cómo se manejan entradas inválidas.
---
# Persona 4 — Pruebas, integración, README y análisis de memoria

Responsabilidades:

Integración: asegurar que las piezas de los otros 3 compilen y funcionen juntas; definir el main que conecta menú → gestor → estructuras.

Pruebas:

Casos normales (registrar, atender, resolver).

Casos límite (primer registro, cola vacía, BST vacío, ID en los extremos).

Casos de error (ID duplicado, ID inexistente, transición inválida, cancelar resuelta).

Archivos de datos de prueba (CSV o script de entrada).

Análisis cualitativo de memoria de las estructuras implementadas (cola y BST): cuánta memoria ocupa cada nodo, overhead de punteros, comparación cualitativa.

README: instrucciones de instalación/compilación/ejecución, versión del lenguaje, dependencias, formato de entrada.

Declaración de uso de IA (si aplica) en el informe.

Conclusiones del informe: cumplimiento, ventajas, limitaciones, mejoras.

Entregables:

main.* integrador.

Carpeta de pruebas + archivos de datos de prueba.

README completo.

Sección del informe: "Pruebas", "Análisis de memoria", "Conclusiones", "Declaración de IA".

Lo que debe poder sustentar: cómo se ejecuta el sistema de punta a punta, qué casos de prueba cubren los requisitos, y el análisis de memoria de las estructuras.