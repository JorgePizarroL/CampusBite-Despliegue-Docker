# Diagrama de despliegue de CampusBite

## 1. Descripción

CampusBite se despliega mediante Docker Compose utilizando contenedores independientes, una red bridge compartida y volúmenes persistentes.

El sistema dispone de dos réplicas de la API REST y un único punto de entrada público mediante Nginx.

## 2. Diagrama de despliegue

```mermaid
flowchart TB
    U["Usuario / Navegador web"]

    subgraph HOST["Equipo anfitrión - Docker Desktop"]
        subgraph RED["Red Docker: interna (bridge)"]

            P["Proxy Nginx<br/>8080 - UID 101"]

            F["Frontend Angular<br/>8080"]

            A1["API REST - Réplica 1<br/>5000"]
            A2["API REST - Réplica 2<br/>5000"]

            K["Apache Kafka 3.7.0<br/>9092 / 9093"]

            DB["PostgreSQL 16.6<br/>5432"]

            C["Cocina<br/>5001"]
            CA["Caja"]
            FA["Facturación"]
            E["Estadísticas<br/>5002"]
            N["Notificaciones<br/>8765"]

            P -->|HTTP| F
            P -->|REST| A1
            P -->|REST| A2
            P -->|REST| C
            P -->|REST| E
            P <-->|WebSocket| N

            A1 <-->|SQL| DB
            A2 <-->|SQL| DB

            A1 -->|pedido-creado| K
            A2 -->|pedido-creado| K

            K -->|pedido-listo| A1
            K -->|pedido-listo| A2

            K -->|pedido-creado| C
            K -->|pedido-creado| CA
            K -->|pedido-creado| FA
            K -->|pedido-creado| E

            C -->|pedido-listo| K
            K -->|pedido-listo| N
        end

        VP[("Volumen postgres_data")]
        VK[("Volumen kafka_data")]

        DB --- VP
        K --- VK
    end

    U <-->|HTTP y WebSocket - Puerto público 8080| P
```

## 3. Componentes desplegados

| Componente | Instancias | Puerto interno | Puerto publicado |
|---|---:|---|---|
| Proxy Nginx | 1 | 8080 | 8080 |
| Frontend Angular | 1 | 8080 | No |
| API REST | 2 | 5000 | No |
| Cocina | 1 | 5001 | No |
| Caja | 1 | No aplica | No |
| Facturación | 1 | No aplica | No |
| Estadísticas | 1 | 5002 | No |
| Notificaciones | 1 | 8765 | No |
| Kafka | 1 | 9092 y 9093 | No |
| PostgreSQL | 1 | 5432 | No |
| Total | 11 | | |

## 4. Redes

La red `interna` permite la resolución de nombres y la comunicación entre los contenedores.

Únicamente Nginx publica un puerto hacia el equipo anfitrión. Los servicios internos se comunican utilizando sus nombres dentro de Docker Compose.

## 5. Volúmenes

| Volumen | Servicio | Responsabilidad |
|---|---|---|
| `postgres_data` | PostgreSQL | Conservar pedidos, claves de idempotencia y eventos pendientes. |
| `kafka_data` | Kafka | Almacenar registros de eventos y datos del broker. |

## 6. Configuración y escalabilidad

La variable `PROXY_PORT` permite modificar el puerto publicado del proxy.

La variable `API_REPLICAS` permite configurar el número de instancias de la API REST.

Las credenciales de PostgreSQL se gestionan mediante variables de entorno. El archivo `.env` se genera localmente y no se incorpora al repositorio.

Las réplicas de la API comparten PostgreSQL y utilizan un grupo de consumidores Kafka para procesar los cambios de estado.

## 7. Evidencias del despliegue

- [Despliegue completo](../evidencias-docker/13-despliegue-completo.png)
- [Aislamiento de servicios internos](../evidencias-docker/20-aislamiento-servicios-internos.png)
- [Continuidad del servicio REST](../evidencias-docker/22-continuidad-servicio-api.png)
- [Proxy sin privilegios root](../evidencias-docker/26B-verificacion-usuario-proxy.png)