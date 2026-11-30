# Pruebas de despliegue Docker – CampusBite

## 1. Objetivo

Validar el comportamiento de CampusBite después de implementar su despliegue mediante Docker Compose, considerando la escalabilidad, persistencia, confiabilidad, aislamiento de servicios y tolerancia a fallos.

## 2. Entorno de pruebas

- Sistema operativo: Windows.
- Herramienta de contenedores: Docker Desktop.
- Orquestación: Docker Compose.
- API REST: Python y Flask.
- Frontend: Angular.
- Broker de mensajería: Apache Kafka 3.7.0.
- Base de datos: PostgreSQL 16.6.
- Proxy inverso: Nginx 1.28.0.
- Réplicas de la API: 2.
- Puerto público: 8080.
- Fecha de ejecución: 30 de noviembre de 2026.

## 3. Resumen de resultados

| ID | Prueba | Resultado |
|---|---|---|
| PD-01 | Escalabilidad con estado en memoria | Inconsistencia detectada |
| PD-02 | Consistencia con PostgreSQL | Satisfactorio |
| PD-03 | Idempotencia entre réplicas | Satisfactorio |
| PD-04 | Persistencia después de eliminar contenedores | Satisfactorio |
| PD-05 | Comunicación entre microservicios | Satisfactorio |
| PD-06 | Integración del frontend | Satisfactorio |
| PD-07 | Notificaciones WebSocket | Satisfactorio |
| PD-08 | Aislamiento de puertos internos | Satisfactorio |
| PD-09 | Continuidad ante caída de una réplica | Satisfactorio |
| PD-10 | Recuperación automática de contenedores | No demostrada |
| PD-11 | Ejecución del proxy sin privilegios root | Satisfactorio |

## 4. Detalle de las pruebas

### PD-01: Escalabilidad con almacenamiento en memoria

**Objetivo:** Identificar el comportamiento de la API al ejecutar dos réplicas con almacenamiento independiente.

**Procedimiento:**

1. Iniciar dos réplicas de la API detrás de Nginx.
2. Crear un pedido mediante REST.
3. Consultar repetidamente el mismo identificador.
4. Identificar la réplica que responde mediante la cabecera X-Backend.

**Resultado observado:** Las consultas alternaron entre respuestas HTTP 200 y HTTP 404 debido a que cada réplica mantenía sus propios pedidos en memoria.

**Conclusión:** El almacenamiento independiente en memoria no permite garantizar la consistencia entre réplicas.

**Evidencias:** Capturas 01 a 03 del directorio `evidencias-docker`.

### PD-02: Consistencia con PostgreSQL

**Objetivo:** Comprobar que ambas réplicas pueden consultar el mismo pedido.

**Procedimiento:**

1. Incorporar PostgreSQL como almacenamiento compartido.
2. Crear un pedido mediante el proxy.
3. Realizar consultas repetidas al mismo identificador.

**Resultado observado:** Las dos réplicas devolvieron HTTP 200 y los mismos datos del pedido.

**Conclusión:** PostgreSQL permite compartir el estado entre las instancias de la API.

**Evidencias:** Capturas 04 a 06.

### PD-03: Idempotencia entre réplicas

**Objetivo:** Evitar la creación duplicada de pedidos ante reintentos.

**Procedimiento:** Enviar nuevamente una solicitud POST utilizando la misma cabecera Idempotency-Key.

**Resultado observado:** Los cuatro reintentos devolvieron HTTP 200, el mismo identificador de pedido y el indicador de duplicado activado.

**Conclusión:** La restricción de unicidad en PostgreSQL permite mantener la idempotencia entre diferentes réplicas.

**Escenario relacionado:** EC-01.

**Evidencia:** Captura 07.

### PD-04: Persistencia de pedidos

**Objetivo:** Verificar que los pedidos sobreviven a la eliminación de los contenedores.

**Procedimiento:**

1. Crear un pedido.
2. Consultar su información mediante REST y PostgreSQL.
3. Ejecutar `docker compose down`.
4. Comprobar que el volumen de PostgreSQL continúa disponible.
5. Iniciar nuevamente el sistema.
6. Consultar el mismo pedido.

**Resultado observado:** El pedido conservó su identificador, estudiante, estado y total después de recrear los contenedores.

**Conclusión:** El volumen postgres_data permite conservar la información independientemente del ciclo de vida de los contenedores.

**Evidencias:** Capturas 08 a 10.

### PD-05: Comunicación entre microservicios

**Objetivo:** Validar la comunicación asíncrona mediante Kafka dentro de Docker.

**Procedimiento:** Crear un pedido mediante REST y revisar los registros de los microservicios consumidores.

**Resultado observado:** Los servicios internos recibieron y procesaron los eventos relacionados con los pedidos.

**Conclusión:** La comunicación mediante Kafka se mantiene dentro del entorno dockerizado.

**Escenarios relacionados:** EC-02 y EC-05.

**Evidencias:** Capturas 11 y 12.

### PD-06: Integración del frontend Angular

**Objetivo:** Comprobar el funcionamiento de Angular sin ejecutar ng serve en el equipo anfitrión.

**Procedimiento:**

1. Acceder a CampusBite mediante localhost:8080.
2. Crear un pedido desde la vista de estudiante.
3. Consultarlo desde la vista de cocina.
4. Marcar el pedido como listo.
5. Consultar las estadísticas desde la vista de administrador.

**Resultado observado:** Las tres interfaces funcionaron mediante el proxy Nginx. El pedido fue recibido por Cocina y las estadísticas reflejaron las ventas procesadas.

**Conclusión:** El frontend puede ejecutarse como un contenedor independiente e integrarse con los servicios internos.

**Evidencias:** Capturas de las interfaces de estudiante, cocina y administrador.

### PD-07: Notificaciones WebSocket

**Objetivo:** Verificar la entrega de notificaciones al estudiante.

**Procedimiento:**

1. Crear un pedido desde Angular.
2. Mantener abierta la vista del estudiante.
3. Marcar el pedido como listo desde Cocina.
4. Revisar la interfaz del estudiante y los registros del servicio de notificaciones.

**Resultado observado:** El estudiante recibió la notificación de pedido listo. Los registros confirmaron la suscripción, el evento recibido y un cliente notificado.

**Conclusión:** WebSockets funciona mediante el proxy Nginx dentro del despliegue Docker.

**Escenario relacionado:** EC-04.

No se realizó una medición formal de latencia ni una prueba con 50 conexiones simultáneas.

### PD-08: Aislamiento de servicios internos

**Objetivo:** Comprobar que los servicios internos no son accesibles directamente desde el equipo anfitrión.

**Procedimiento:** Utilizar Test-NetConnection para verificar los puertos de los servicios.

| Puerto | Servicio | Accesible directamente |
|---|---|---|
| 8080 | Proxy Nginx | Sí |
| 5000 | API REST | No |
| 5001 | Cocina | No |
| 5002 | Estadísticas | No |
| 8765 | Notificaciones | No |
| 9092 | Kafka | No |
| 5432 | PostgreSQL | No |

**Conclusión:** El proxy constituye el único punto de entrada publicado hacia el equipo anfitrión.

### PD-09: Tolerancia a fallos de la API

**Objetivo:** Verificar la continuidad del servicio REST durante la caída de una réplica.

**Procedimiento:**

1. Generar 20 solicitudes POST de manera secuencial.
2. Detener una réplica durante la ejecución.
3. Observar las respuestas HTTP y la cabecera X-Backend.
4. Recuperar manualmente la réplica detenida.
5. Consultar PostgreSQL para verificar los pedidos almacenados.

**Resultados:**

| Indicador | Valor observado |
|---|---|
| Solicitudes realizadas | 20 |
| Solicitudes exitosas | 20 |
| Solicitudes fallidas | 0 |
| Respuestas HTTP 201 | 20 |
| Pedidos almacenados | 20 |
| Total registrado | $70.00 |
| Disponibilidad observada durante la prueba | 100% |

Antes de detener la réplica, Nginx distribuyó las solicitudes entre dos instancias. Después de la caída, la instancia restante continuó atendiendo los pedidos.

**Conclusión:** La API mantuvo la continuidad del servicio durante las condiciones evaluadas y no se perdieron los pedidos registrados.

**Evidencias:**

- [Caída de una réplica](evidencias-docker/21-caida-replica-api.png)
- [Continuidad del servicio](evidencias-docker/22-continuidad-servicio-api.png)
- [Recuperación de las réplicas](evidencias-docker/23-recuperacion-replicas-api.png)
- [Persistencia durante el fallo](evidencias-docker/24-persistencia-durante-fallo.png)

### PD-10: Recuperación automática

**Objetivo:** Comprobar el reinicio automático de una instancia ante un fallo de proceso.

**Procedimiento:** Intentar finalizar el proceso principal del contenedor mediante señales del sistema operativo y consultar su contador de reinicios.

**Resultado observado:** El contador de reinicios permaneció en cero. Los intentos no consiguieron provocar una terminación efectiva del proceso principal.

La política restart: unless-stopped se encuentra configurada, pero su funcionamiento automático no pudo demostrarse mediante esta prueba.

**Conclusión:** La recuperación automática requiere una prueba adicional. La recuperación manual de la réplica sí fue comprobada.

### PD-11: Ejecución sin privilegios root

**Objetivo:** Comprobar que el proxy funciona utilizando un usuario sin privilegios administrativos.

**Procedimiento:**

1. Utilizar la imagen nginxinc/nginx-unprivileged.
2. Ejecutar `docker compose exec proxy id`.
3. Consultar el estado de los contenedores.
4. Realizar una solicitud HTTP al frontend.

**Resultado observado:**

- UID del proxy: 101.
- Usuario: nginx.
- Estado del proxy: healthy.
- Respuesta HTTP: 200 OK.
- Contenedores activos: 11.

**Conclusión:** El proxy funciona correctamente sin ejecutar su proceso como usuario root.

**Evidencias:**

- [Estado del despliegue](evidencias-docker/26-proxy-no-root-y-healthcheck.png)
- [Usuario del proxy](evidencias-docker/26B-verificacion-usuario-proxy.png)

## 5. Limitaciones identificadas

- PostgreSQL, Kafka y Nginx mantienen una sola instancia.
- Cocina y Estadísticas mantienen información derivada en memoria.
- La recuperación completa del estado de los consumidores no fue comprobada.
- Caja y Facturación no cuentan con healthchecks específicos.
- Algunos healthchecks verifican disponibilidad del endpoint o puerto, pero no el estado completo de las dependencias.
- La recuperación automática no pudo demostrarse experimentalmente.
- Los puertos internos utilizados por Nginx permanecen definidos en su archivo de configuración.
- No se realizaron pruebas formales de carga ni mediciones de todas las latencias establecidas en los escenarios originales.

## 6. Conclusión general

Las pruebas permitieron identificar las limitaciones del almacenamiento en memoria y comprobar las mejoras obtenidas mediante PostgreSQL, Docker Compose y Nginx.

Se verificó la consistencia entre réplicas, la persistencia de pedidos, la idempotencia compartida, el aislamiento de puertos internos y la continuidad de la API ante la caída de una instancia.

También se comprobó la integración de REST, Kafka y WebSockets con el frontend Angular dentro del entorno dockerizado.

Los resultados corresponden a las condiciones evaluadas y no constituyen una garantía de disponibilidad absoluta en producción.

---

## PD-12. Validación del despliegue desde un clon limpio

**Objetivo:** comprobar la reproducibilidad del despliegue utilizando únicamente los archivos disponibles en GitHub.

**Procedimiento:**

1. Detener el despliegue original conservando sus volúmenes.
2. Clonar el repositorio en un directorio independiente.
3. Verificar que el archivo `.env` no exista inicialmente.
4. Ejecutar `powershell -ExecutionPolicy Bypass -File .\iniciar.ps1`.
5. Comprobar los contenedores y el acceso mediante HTTP.
6. Crear un pedido y verificar la notificación de pedido listo.

**Resultados obtenidos:**

- Clonado exitoso del repositorio.
- Generación automática del archivo `.env`.
- Inicio de los 11 contenedores.
- Dos réplicas saludables de la API REST.
- Respuesta HTTP 200 OK.
- Funcionamiento del frontend y recepción de notificaciones.

**Resultado:** satisfactorio.

**Limitación:** la prueba se realizó en un directorio independiente del mismo equipo, con posibilidad de reutilizar la caché de Docker. No se realizó en una computadora diferente.

**Evidencias:**

- [Validación desde un clon limpio](evidencias-docker/27-validacion-clon-limpio.png)
- [Prueba funcional](evidencias-docker/28-prueba-funcional-clon-limpio.png)

---

## PD-13. Cambio de puerto público y escalabilidad configurable

**Objetivo:** comprobar que el puerto público y el número de réplicas pueden modificarse mediante variables de entorno sin cambiar el código fuente.

**Configuración aplicada:**

```env
PROXY_PORT=8081
API_REPLICAS=3
```

**Resultados obtenidos:**

- Tres réplicas saludables de la API REST.
- Proxy Nginx saludable.
- Puerto público 8081 redirigido al puerto interno 8080.
- Respuesta HTTP 200 OK.
- Acceso correcto a la interfaz Angular desde el nuevo puerto.

**Resultado:** satisfactorio.

**Evidencias:**

- [Cambio de puerto y réplicas](evidencias-docker/29-cambio-puerto-y-replicas.png)
- [Frontend en el puerto 8081](evidencias-docker/29B-frontend-puerto-8081.png)
