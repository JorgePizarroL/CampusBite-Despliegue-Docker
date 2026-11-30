# ADR-007: Estrategia de escalabilidad de los servicios de CampusBite

## 1. Contexto

CampusBite utiliza REST para la gestión de pedidos, Kafka para la distribución asíncrona de eventos y WebSockets para las notificaciones.

La práctica de despliegue requiere ejecutar al menos dos réplicas de la API REST y analizar qué componentes pueden escalar horizontalmente según sus mecanismos de comunicación y la gestión de su estado.

No todos los servicios presentan las mismas condiciones para incorporar nuevas instancias.

## 2. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Resultado |
|---|---|---|---|
| Una instancia por servicio | Configuración sencilla. | Menor disponibilidad y capacidad de procesamiento. | Descartada para la API |
| Replicar todos los servicios | Posibilidad de distribuir la carga. | Puede provocar inconsistencias de estado y problemas de distribución de eventos. | Descartada |
| Escalabilidad selectiva | Permite replicar los componentes preparados para ello. | Requiere analizar las responsabilidades y el estado de cada servicio. | Seleccionada |

## 3. Decisión

Se selecciona una estrategia de escalabilidad horizontal selectiva.

La API REST se despliega inicialmente con dos réplicas mediante Docker Compose y utiliza Nginx para distribuir las solicitudes.

El número de réplicas puede configurarse mediante la variable `API_REPLICAS`.

PostgreSQL permite compartir el estado de los pedidos y las claves de idempotencia entre las instancias de la API.

Los demás componentes mantienen una instancia en el despliegue actual.

| Servicio | Mecanismo | Escalabilidad | Justificación |
|---|---|---|---|
| API de pedidos | REST y Kafka | Implementada | Comparte el estado mediante PostgreSQL. |
| Frontend | HTTP | Viable | Sirve archivos estáticos y no mantiene estado de pedidos en el servidor web. |
| Caja | Kafka | Condicionada | Depende de las particiones, grupos de consumidores y control de duplicados. |
| Facturación | Kafka | Condicionada | Requiere garantizar la consistencia de los registros procesados. |
| Cocina | Kafka y REST | No implementada | Mantiene el estado de los pedidos en memoria. |
| Estadísticas | Kafka y REST | No implementada | Mantiene acumuladores y estadísticas en memoria. |
| Notificaciones | Kafka y WebSockets | No implementada | Mantiene conexiones y suscripciones locales. |
| Kafka | Mensajería asíncrona | No implementada | Se utiliza un único broker. |
| PostgreSQL | SQL | No implementada | Se utiliza una única instancia de base de datos. |
| Nginx | HTTP y WebSockets | No implementada | Se utiliza un único proxy de entrada. |

## 4. Justificación de la selección

**Escalabilidad:** La API puede incorporar nuevas instancias sin mantener pedidos independientes en memoria.

**Disponibilidad:** La caída de una réplica no necesariamente interrumpe el acceso al servicio REST.

**Confiabilidad:** PostgreSQL mantiene las restricciones de unicidad y el estado compartido.

**Rendimiento:** Kafka desacopla el procesamiento interno de las solicitudes realizadas por los estudiantes.

La escalabilidad de los consumidores Kafka depende del número de particiones disponibles y de la distribución de los consumidores dentro de sus grupos.

La escalabilidad de WebSockets requiere una estrategia adicional para coordinar las conexiones y garantizar que las notificaciones lleguen a la instancia que mantiene la sesión del estudiante.

## 5. Consecuencias

### Consecuencias positivas

- Distribución de solicitudes entre las réplicas de la API.
- Continuidad del servicio ante la caída de una instancia.
- Configuración del número de réplicas mediante variables de entorno.
- Separación entre el procesamiento REST y los consumidores asíncronos.

### Consecuencias negativas

- No todos los microservicios pueden replicarse directamente.
- PostgreSQL, Kafka y Nginx mantienen puntos únicos de fallo.
- Los consumidores con estado local requieren mecanismos adicionales de persistencia o reconstrucción.
- Las conexiones WebSocket requieren coordinación para escalar horizontalmente.
- La política de reinicio automático está configurada, pero su funcionamiento no pudo demostrarse mediante las pruebas realizadas.

## 6. Relación con los requisitos y atributos de calidad

| Escenario | Atributo de calidad | Relación con la decisión |
|---|---|---|
| EC-01 | Confiabilidad | Idempotencia compartida entre las réplicas. |
| EC-02 | Disponibilidad y tolerancia a fallos | Continuidad del servicio REST ante la caída de una réplica. |
| EC-03 | Disponibilidad | Identificación de las limitaciones de las conexiones WebSocket locales. |
| EC-05 | Rendimiento y escalabilidad | Distribución de solicitudes y procesamiento asíncrono. |

Durante la prueba de tolerancia a fallos se realizaron 20 solicitudes de creación de pedidos mientras se detenía una réplica de la API.

Las 20 solicitudes finalizaron con HTTP 201 y PostgreSQL confirmó el almacenamiento de los 20 pedidos, con un total acumulado de 70 dólares.

La recuperación de la réplica detenida se realizó manualmente.

Esta prueba demuestra continuidad de la API en las condiciones evaluadas, pero no sustituye la prueba específica de recuperación de consumidores Kafka definida en EC-02.

## 7. Conclusión

La escalabilidad selectiva permite aprovechar las características de cada mecanismo de comunicación sin introducir inconsistencias adicionales.

La API REST es el componente cuya escalabilidad horizontal fue implementada y comprobada durante esta práctica. Los demás servicios requieren condiciones adicionales antes de aumentar su número de instancias.