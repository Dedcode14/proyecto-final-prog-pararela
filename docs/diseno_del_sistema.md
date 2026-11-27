# Diseño del sistema

## Arquitectura
El programa recibe un conjunto de señales de vibración y, para cada una, aplica un filtro en frecuencia, calcula su espectro y decide si aparece la frecuencia de falla. Existen tres versiones con la misma interfaz y el mismo resultado: secuencial, con hilos y con procesos. El programa principal reparte el trabajo en bloques de 10 señales mediante una cola de tareas. Varios trabajadores toman bloques, los procesan y depositan el resultado en una cola de resultados. Al final, el programa principal ordena los resultados por la posición inicial del bloque.

## Componentes
- Programa principal: crea los datos, llena la cola de tareas, lanza los trabajadores y reúne los resultados.
- Cola de tareas: contiene los bloques de señales por procesar y un marcador de fin por cada trabajador.
- Trabajadores (hilos o procesos): toman bloques, procesan cada señal y envían el resultado.
- Cola de resultados: recibe pares (posición inicial, lista de resultados).
- Memoria compartida (solo en procesos): guarda las señales una sola vez para que los procesos las lean sin copiarlas.
- Contador de progreso: cuenta las señales procesadas y está protegido con un candado.

## Flujos concurrentes
El flujo es productor-consumidor: el programa principal produce tareas y los trabajadores las consumen. Los trabajadores a su vez producen resultados que el programa principal consume. Cada trabajador termina cuando recibe el marcador de fin.

## Variables y colas compartidas
Cola de tareas, cola de resultados, contador de progreso y, en procesos, el bloque de memoria compartida con las señales.

## Problemas y soluciones
| Problema | Solución |
|---|---|
| Condición de carrera en el contador de progreso | Candado (lock) al actualizarlo |
| Bloqueo si se espera a los procesos antes de leer los resultados | Leer todos los resultados antes de esperar a los procesos |
| Trabajador que nunca termina | Un marcador de fin por trabajador |
| Costo de copiar los datos a cada proceso | Memoria compartida |
| Fuga de memoria compartida | Cerrarla y liberarla siempre al terminar |
| Resultados desordenados | Ordenarlos por la posición inicial del bloque |
