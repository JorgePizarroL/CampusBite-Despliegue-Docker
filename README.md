# CampusBite – Despliegue de sistemas distribuidos con Docker

CampusBite es un sistema distribuido para la gestión de pedidos de una cafetería universitaria.

El proyecto integra REST, Apache Kafka y WebSockets mediante una arquitectura de microservicios desplegada con Docker Compose.

## 1. Objetivo

Implementar un despliegue reproducible de CampusBite mediante contenedores, incorporando persistencia de datos, escalabilidad horizontal de la API, aislamiento de servicios internos y tolerancia a fallos.

## 2. Tecnologías utilizadas

| Tecnología | Responsabilidad |
|---|---|
| Angular | Interfaz de usuario |
| Python 3.12 | Implementación de microservicios |
| Flask | API REST |
| Apache Kafka 3.7.0 | Comunicación asíncrona |
| WebSockets | Notificaciones en tiempo real |
| PostgreSQL 16.6 | Persistencia de pedidos |
| Nginx 1.28.0 | Proxy inverso y balanceo |
| Docker Compose | Despliegue de contenedores |

## 3. Requisitos previos

- Git.
- Docker Desktop o Docker Engine con Docker Compose.
- Docker en ejecución.
- PowerShell para utilizar el script de inicio en Windows.

No es necesario instalar Python, Node.js, Angular CLI, PostgreSQL o Kafka directamente en el equipo anfitrión.

## 4. Instalación y ejecución

Clonar el repositorio:

```bash
git clone https://github.com/JorgePizarroL/CampusBite-Despliegue-Docker.git
cd CampusBite-Despliegue-Docker
```

Desde Windows, ejecutar:

```powershell
powershell -ExecutionPolicy Bypass -File .\iniciar.ps1
```

El script genera el archivo `.env` cuando no existe, configura una contraseña local para PostgreSQL y ejecuta Docker Compose para construir e iniciar los contenedores.

El primer inicio puede tardar varios minutos debido a la descarga de imágenes y la construcción de los servicios.

Una vez iniciado el sistema, acceder a:

http://localhost:8080

## 5. Interfaces disponibles

| Interfaz | Dirección |
|---|---|
| Estudiante | http://localhost:8080/estudiante |
| Cocina | http://localhost:8080/cocina |
| Administrador | http://localhost:8080/admin |

El frontend se ejecuta dentro de Docker. No es necesario ejecutar `ng serve`.

## 6. Arquitectura de comunicación

### REST

Permite crear pedidos, consultar su estado, gestionar pedidos desde Cocina y consultar estadísticas.

La API se ejecuta mediante dos réplicas detrás de Nginx.

### Kafka

Distribuye eventos de forma asíncrona entre los microservicios mediante los tópicos:

- `pedido-creado`
- `pedido-listo`

### WebSockets

Permite notificar al estudiante cuando su pedido está listo.

Las conexiones WebSocket se establecen mediante el proxy Nginx.

## 7. Servicios desplegados

| Servicio | Instancias | Puerto interno |
|---|---:|---|
| Proxy Nginx | 1 | 8080 |
| Frontend Angular | 1 | 8080 |
| API REST | 2 | 5000 |
| Cocina | 1 | 5001 |
| Caja | 1 | No aplica |
| Facturación | 1 | No aplica |
| Estadísticas | 1 | 5002 |
| Notificaciones | 1 | 8765 |
| Kafka | 1 | 9092 |
| PostgreSQL | 1 | 5432 |

Únicamente el proxy publica un puerto hacia el equipo anfitrión.

## 8. Variables de entorno

El archivo `.env.example` contiene la plantilla de configuración.

| Variable | Valor predeterminado o propósito |
|---|---|
| PROXY_PORT | 8080 |
| API_REPLICAS | 2 |
| API_PORT | 5000 |
| COCINA_PORT | 5001 |
| ESTADISTICAS_PORT | 5002 |
| WEBSOCKET_PORT | 8765 |
| KAFKA_BROKER | kafka:9092 |
| POSTGRES_DB | campusbite |
| POSTGRES_USER | campusbite |
| POSTGRES_PASSWORD | Contraseña generada localmente |

El archivo `.env` no debe incorporarse al repositorio.

### Cambiar el puerto público

Modificar en `.env`:

```env
PROXY_PORT=8081
```

Aplicar los cambios:

```bash
docker compose up -d
```

Acceder a http://localhost:8081.

### Cambiar el número de réplicas

Modificar en `.env`:

```env
API_REPLICAS=3
```

Aplicar los cambios:

```bash
docker compose up -d
docker compose ps api
```

Los puertos internos deben mantenerse en sus valores predeterminados mientras no se actualice la configuración correspondiente de Nginx.

## 9. Persistencia

El despliegue utiliza dos volúmenes:

- `postgres_data`: pedidos, claves de idempotencia y eventos pendientes.
- `kafka_data`: registros y datos del broker Kafka.

Para detener el sistema:

```bash
docker compose down
```

Para iniciarlo nuevamente:

```bash
docker compose up -d
```

Los volúmenes se conservan al ejecutar docker compose down.

Advertencia: ejecutar `docker compose down -v` elimina los volúmenes y sus datos.

## 10. Comandos de administración

Consultar contenedores:

```bash
docker compose ps
```

Consultar registros:

```bash
docker compose logs
```

Consultar registros de la API:

```bash
docker compose logs api
```

Consultar registros de notificaciones:

```bash
docker compose logs notificaciones
```

Validar la configuración:

```bash
docker compose config --quiet
```

## 11. Pruebas realizadas

Se realizaron pruebas de:

- Escalabilidad con almacenamiento en memoria.
- Consistencia entre réplicas mediante PostgreSQL.
- Idempotencia compartida.
- Persistencia después de eliminar contenedores.
- Comunicación mediante Kafka.
- Integración de Angular.
- Notificaciones mediante WebSockets.
- Aislamiento de puertos internos.
- Continuidad de la API ante la caída de una réplica.
- Ejecución del proxy sin privilegios root.

Durante la prueba de tolerancia a fallos, las 20 solicitudes realizadas obtuvieron HTTP 201 y los 20 pedidos fueron almacenados correctamente en PostgreSQL.

## 12. Documentación

- [ADR-004: Selección de mecanismos](docs/ADR/ADR-004-SELECCION-DE-MECANISMOS.md)
- [ADR-005: Persistencia](docs/ADR/ADR-005-PERSISTENCIA.md)
- [ADR-006: Redes y exposición](docs/ADR/ADR-006-REDES-Y-EXPOSICION.md)
- [ADR-007: Escalabilidad](docs/ADR/ADR-007-ESCALABILIDAD.md)
- [Escenarios de atributos de calidad](docs/arquitectura/atributos-calidad/escenarios-calidad.md)
- [Diagrama de despliegue](docs/arquitectura/diagrama-despliegue.md)
- [Pruebas de despliegue](docs/pruebas-despliegue-docker.md)
- [Evidencias](docs/evidencias-docker/)
- [Bitácora de uso de inteligencia artificial](docs/bitacora-IA/bitacora.md)

## 13. Limitaciones

La escalabilidad horizontal fue implementada y comprobada en la API REST.

Los consumidores con estado en memoria y el servicio de notificaciones requieren mecanismos adicionales para escalar horizontalmente.

La política de reinicio automático se encuentra configurada, aunque su funcionamiento no pudo demostrarse experimentalmente.

El despliegue corresponde a un entorno académico y no incorpora todas las medidas de seguridad y alta disponibilidad requeridas en producción.

## 14. Conclusión

CampusBite integra tres mecanismos de comunicación dentro de un despliegue basado en contenedores.

La incorporación de PostgreSQL, Nginx y Docker Compose permite mejorar la consistencia de los datos, la reproducibilidad del entorno y la continuidad del servicio REST ante fallos parciales.