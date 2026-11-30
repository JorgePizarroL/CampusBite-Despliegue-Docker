# ADR-005: Persistencia y gestión del estado de los pedidos

## 1. Contexto

CampusBite almacenaba inicialmente los pedidos y las claves de idempotencia en la memoria de la API REST.

Durante la práctica de despliegue mediante Docker se implementaron dos réplicas de la API de pedidos detrás de un proxy Nginx.

Las pruebas iniciales demostraron que un pedido registrado en una réplica no podía consultarse desde la otra, debido a que cada instancia mantenía su propio estado en memoria. Además, eliminar los contenedores provocaba la pérdida de los datos almacenados localmente.

Por esta razón, fue necesario incorporar un mecanismo de persistencia compartido entre las réplicas.

## 2. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Resultado |
|---|---|---|---|
| Almacenamiento en memoria | Implementación sencilla y acceso rápido. | Pérdida de datos al reiniciar y falta de consistencia entre réplicas. | Descartada |
| SQLite | Persistencia mediante archivos y configuración sencilla. | Limitaciones de concurrencia y gestión del acceso compartido. | Descartada |
| PostgreSQL | Persistencia, transacciones, restricciones de unicidad y acceso concurrente. | Requiere administrar un servicio adicional. | Seleccionada |

## 3. Decisión

Se selecciona PostgreSQL como mecanismo de persistencia de los pedidos y las claves de idempotencia.

Las réplicas de la API utilizan una misma base de datos desplegada mediante Docker Compose.

Se utiliza el volumen `postgres_data` para conservar la información independientemente del ciclo de vida de los contenedores.

La base de datos mantiene una restricción de unicidad sobre las claves de idempotencia para evitar el registro duplicado de pedidos entre réplicas.

También se incorpora una tabla de eventos pendientes para registrar el pedido y su evento asociado dentro de una misma transacción, permitiendo reintentar posteriormente su publicación en Kafka.

Kafka utiliza un volumen independiente denominado `kafka_data` para almacenar sus registros.

## 4. Justificación de la selección

**Confiabilidad:** Las restricciones de unicidad permiten controlar los reintentos de solicitudes REST desde diferentes réplicas.

**Disponibilidad:** Los pedidos permanecen almacenados aunque una instancia de la API se detenga.

**Escalabilidad:** Las réplicas de la API pueden compartir el estado persistente sin depender de estructuras locales en memoria.

**Mantenibilidad:** La gestión de los datos se separa del ciclo de vida de los contenedores de aplicación.

## 5. Consecuencias

### Consecuencias positivas

- Persistencia de pedidos después de eliminar y recrear los contenedores.
- Consistencia de las consultas entre réplicas.
- Control compartido de idempotencia.
- Posibilidad de reintentar la publicación de eventos pendientes.
- Separación entre el almacenamiento y la ejecución de la API.

### Consecuencias negativas

- Se incorpora una dependencia adicional de PostgreSQL.
- La base de datos constituye un punto único de fallo.
- La publicación de eventos puede generar duplicados ante determinados fallos.
- Los consumidores deben gestionar adecuadamente la duplicación de eventos.
- Cocina y Estadísticas todavía mantienen información derivada en memoria, cuya recuperación completa no está garantizada.

## 6. Relación con los requisitos y atributos de calidad

| Escenario | Atributo de calidad | Relación con la decisión |
|---|---|---|
| EC-01 | Confiabilidad e idempotencia | Restricción de unicidad compartida entre réplicas. |
| EC-02 | Disponibilidad y tolerancia a fallos | Persistencia de pedidos y almacenamiento de eventos en Kafka. |
| EC-03 | Disponibilidad | Posibilidad de consultar mediante REST el estado persistido del pedido. |
| EC-05 | Rendimiento y escalabilidad | Separación del registro del pedido y el procesamiento asíncrono. |

Las pruebas realizadas comprobaron la consistencia entre réplicas, la idempotencia compartida y la conservación de los pedidos después de ejecutar `docker compose down` y volver a iniciar el sistema.

No se verificaron todos los límites temporales definidos en los escenarios originales.

## 7. Conclusión

PostgreSQL permite solucionar la inconsistencia provocada por el almacenamiento independiente en memoria de las réplicas de la API.

La persistencia compartida constituye una base para el despliegue escalable de CampusBite, aunque todavía existen oportunidades de mejora en la recuperación del estado de los consumidores y en la disponibilidad de la base de datos.