# ADR-006: Redes y exposición de servicios en el despliegue de CampusBite

## 1. Contexto

CampusBite está compuesto por diferentes microservicios que utilizan REST, Kafka y WebSockets para intercambiar información.

Durante la ejecución manual, los servicios utilizaban diferentes puertos del equipo anfitrión. Esta configuración dificultaba la administración del acceso y permitía establecer conexiones directas con servicios internos.

La práctica de despliegue requiere controlar la exposición de los contenedores y establecer un único punto de entrada al sistema.

## 2. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Resultado |
|---|---|---|---|
| Publicar todos los puertos | Facilita las pruebas individuales. | Expone innecesariamente los servicios internos. | Descartada |
| Publicar directamente la API y el frontend | Reduce parcialmente los puertos publicados. | Mantiene múltiples puntos de entrada. | Descartada |
| Proxy inverso Nginx y red privada de Docker | Centraliza el acceso y evita publicar los puertos internos. | Requiere configurar el enrutamiento. | Seleccionada |

## 3. Decisión

Se selecciona Nginx como único punto de entrada público a CampusBite.

Docker Compose configura una red de tipo bridge denominada `interna`, utilizada para la comunicación entre los contenedores.

Únicamente el proxy publica un puerto hacia el equipo anfitrión, cuyo valor predeterminado es 8080 y puede modificarse mediante la variable `PROXY_PORT`.

Nginx distribuye las solicitudes utilizando las siguientes rutas:

| Ruta | Servicio de destino |
|---|---|
| `/` | Frontend Angular |
| `/pedidos` | Réplicas de la API REST |
| `/cocina/pedidos` | Microservicio de Cocina |
| `/estadisticas` | Microservicio de Estadísticas |
| `/ws` | Microservicio de Notificaciones |

PostgreSQL, Kafka y los demás servicios no publican sus puertos directamente hacia el equipo anfitrión.

El proxy y el servidor web del frontend utilizan imágenes de Nginx sin privilegios root.

## 4. Justificación de la selección

**Seguridad:** Se reduce la exposición directa de los servicios internos y de la base de datos.

**Interoperabilidad:** Nginx permite gestionar solicitudes HTTP y conexiones WebSocket desde un mismo punto de entrada.

**Mantenibilidad:** El frontend utiliza rutas relativas y no necesita conocer las direcciones internas de los microservicios.

**Disponibilidad:** El proxy permite distribuir solicitudes REST entre diferentes réplicas de la API.

## 5. Consecuencias

### Consecuencias positivas

- Un único puerto publicado hacia el exterior.
- Acceso centralizado al frontend y a los servicios utilizados por la aplicación.
- Comunicación interna mediante nombres de servicios de Docker.
- Reducción de la exposición directa de Kafka y PostgreSQL.
- Posibilidad de modificar el puerto público sin recompilar Angular.

### Consecuencias negativas

- Nginx constituye un punto único de entrada y de fallo.
- Una configuración incorrecta del proxy puede afectar las solicitudes REST o WebSocket.
- Los puertos internos de los destinos todavía están definidos directamente en la configuración de Nginx.
- La red bridge compartida no establece aislamiento individual entre los microservicios.
- El proxy no incorpora autenticación ni cifrado TLS en esta práctica.

## 6. Relación con los requisitos y atributos de calidad

| Escenario | Atributo de calidad | Relación con la decisión |
|---|---|---|
| EC-01 | Confiabilidad | Las solicitudes REST se distribuyen entre réplicas con idempotencia compartida. |
| EC-03 | Disponibilidad | El proxy permite establecer conexiones WebSocket y consultar pedidos mediante REST. |
| EC-04 | Rendimiento | Se mantiene el canal WebSocket para las notificaciones. |
| EC-05 | Rendimiento y escalabilidad | Nginx distribuye las solicitudes entre las réplicas de la API. |

Adicionalmente, se incorpora la seguridad como atributo relacionado con el aislamiento de los puertos internos.

Las pruebas desde Windows comprobaron que el puerto 8080 era accesible, mientras que los puertos 5000, 5001, 5002, 8765, 9092 y 5432 no eran accesibles directamente mediante localhost.

También se comprobó que el proxy se ejecuta con UID 101 y responde correctamente a las solicitudes HTTP.

## 7. Conclusión

El uso de Nginx y una red de Docker permite centralizar el acceso a CampusBite y evitar la publicación directa de los puertos internos.

Esta decisión conserva los mecanismos de comunicación seleccionados en el ADR-004 y facilita el despliegue integrado de la aplicación.