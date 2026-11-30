# BITÁCORA DE USO DE INTELIGENCIA ARTIFICIAL – CampusBite

**Herramienta utilizada:** ChatGPT

## Registro de consultas

| Decisión | Propuesta del grupo (antes de la IA) | Prompt utilizado (captura) | Qué sugirió la IA | Qué aceptó o descartó y por qué | Evidencia que lo respalda |
|---|---|---|---|---|---|
| **Integrante 1: Implementación de API REST y gestión de pedidos** | Se propuso desarrollar un servicio REST con Flask para permitir que los estudiantes registren pedidos y consulten su estado. También se consideró necesario evitar que un mismo pedido se registre varias veces por reintentos del cliente. | Consulta por verificar: ¿Cómo implementar una API REST con Flask para registrar y consultar pedidos, utilizando una clave de idempotencia para evitar pedidos duplicados? | La IA sugirió utilizar métodos HTTP, separar las rutas para crear y consultar pedidos y utilizar una clave `Idempotency-Key` para identificar solicitudes repetidas. | Se adoptó la estructura de endpoints REST y el uso de la clave de idempotencia. Se realizaron ajustes para adaptarlos a la estructura del backend y a las necesidades del proyecto. | `backend/api/api_pedidos.py`. Endpoints `POST /pedidos` y `GET /pedidos/<id>`. |
| **Integrante 2: Comunicación entre microservicios mediante Kafka** | Se propuso utilizar Kafka para comunicar los servicios de manera asíncrona, evitando que todos los componentes dependieran de una comunicación directa. Se definieron eventos para representar la creación y finalización de pedidos. | Consulta por verificar: ¿Cómo implementar productores y consumidores de Kafka en Python para comunicar microservicios mediante tópicos y eventos? | La IA explicó el funcionamiento de productores, consumidores, brokers y tópicos. También orientó sobre cómo utilizar eventos para informar a otros servicios cuando se crea o se termina un pedido. | Se adoptó la comunicación mediante eventos y la utilización de los tópicos `pedido-creado` y `pedido-listo`. Las recomendaciones se adaptaron a la configuración de Kafka mediante Docker y a los servicios desarrollados en Python. | Configuración de Kafka en `backend/docker-compose.yml`, tópico `pedido-creado`, tópico `pedido-listo` y código de los productores y consumidores. |
| **Integrante 3: Frontend e integración de servicios** | Se planteó desarrollar las interfaces de estudiante, cocina y administrador utilizando Angular, conectándolas con los servicios REST del backend. También se consideró necesario recibir notificaciones cuando un pedido cambiara de estado. | Consultas sobre integración de Angular con servicios REST y WebSockets, actualización de pedidos en los paneles y recepción de notificaciones en tiempo real. | La IA proporcionó ejemplos de código y orientaciones para conectar Angular con Flask, consumir los endpoints REST, establecer conexiones WebSocket y actualizar la información de las interfaces. | Se utilizaron las recomendaciones que se adaptaban a la estructura del proyecto. Se implementaron ajustes para consultar los pedidos, actualizar el panel de cocina y recibir notificaciones. También se realizaron pruebas para verificar la integración. | Código del frontend Angular, servicios de comunicación REST y WebSocket, páginas de estudiante, cocina y administrador. |

## Reflexión sobre el uso de IA

La inteligencia artificial fue utilizada como herramienta de apoyo durante el desarrollo de CampusBite para comprender conceptos, resolver errores y obtener orientaciones sobre la implementación de los mecanismos de comunicación y la integración de los servicios.

Las sugerencias proporcionadas por ChatGPT no se aplicaron automáticamente. El equipo revisó las respuestas, realizó modificaciones cuando fue necesario y efectuó pruebas para comprobar que las soluciones funcionaran en el entorno del proyecto.

Se identificó que algunas respuestas requerían ajustes para adaptarse a las tecnologías, estructura y necesidades de CampusBite. Por ejemplo, fue necesario adaptar las recomendaciones de comunicación a los servicios desarrollados con Flask, Kafka y Angular.

Por ello, la IA fue utilizada como apoyo al aprendizaje y al desarrollo, sin reemplazar el análisis, las decisiones ni el trabajo de los integrantes.

---

# Registro de uso de IA – Práctica de despliegue Docker

Fecha: 30 de noviembre de 2026.

---

# Bitácora de uso de inteligencia artificial – Despliegue Docker de CampusBite

## 1. Información general

**Herramienta utilizada:** ChatGPT.

**Fecha:** 30 de noviembre de 2026.

**Proyecto:** CampusBite.

**Actividad:** Despliegue de sistemas distribuidos mediante Docker.

## 2. Registro de consultas

| ID | Consulta realizada | Respuesta u orientación de la IA | Aplicación en el proyecto |
|---|---|---|---|
| IA-01 | ¿Cómo desplegar los microservicios existentes mediante Docker? | Orientación sobre Dockerfiles, imágenes versionadas y Docker Compose. | Construcción de contenedores independientes. |
| IA-02 | ¿Cómo ejecutar dos réplicas de la API REST? | Configuración de réplicas y balanceo mediante Nginx. | Implementación de escalabilidad horizontal. |
| IA-03 | ¿Por qué un pedido devuelve HTTP 200 y posteriormente HTTP 404? | Identificación del estado independiente en memoria de las réplicas. | Registro de la inconsistencia y análisis de alternativas de persistencia. |
| IA-04 | ¿Cómo compartir los pedidos entre réplicas? | Propuesta de PostgreSQL y almacenamiento persistente mediante volúmenes. | Sustitución del almacenamiento en memoria de la API. |
| IA-05 | ¿Cómo evitar pedidos duplicados? | Uso de restricciones de unicidad, transacciones y claves de idempotencia. | Implementación de idempotencia compartida. |
| IA-06 | ¿Cómo reducir el riesgo de perder eventos después de registrar un pedido? | Orientación sobre el patrón de eventos pendientes y reintentos de publicación. | Incorporación de una tabla de eventos pendientes. |
| IA-07 | ¿Cómo conectar los microservicios con Kafka dentro de Docker? | Uso de nombres de servicios y variables de entorno en lugar de localhost. | Adaptación de las conexiones internas. |
| IA-08 | ¿Cómo ejecutar Angular sin ng serve? | Construcción del frontend y publicación de archivos estáticos mediante Nginx. | Dockerización del frontend. |
| IA-09 | ¿Cómo integrar REST y WebSockets mediante un único puerto? | Configuración de rutas y cabeceras de actualización de protocolo en Nginx. | Integración del frontend y los servicios internos. |
| IA-10 | ¿Cómo comprobar que los puertos internos no están expuestos? | Uso de Test-NetConnection y consultas HTTP al proxy. | Prueba de aislamiento de servicios. |
| IA-11 | ¿Cómo comprobar la tolerancia a fallos de la API? | Generación de solicitudes y detención de una réplica durante la prueba. | Verificación de 20 pedidos exitosos. |
| IA-12 | ¿Cómo comprobar la recuperación automática? | Uso de señales de terminación y consulta del contador de reinicios. | Prueba no concluyente, documentada como limitación. |
| IA-13 | ¿Cómo ejecutar Nginx sin privilegios root? | Uso de una imagen sin privilegios y adaptación de rutas temporales. | Configuración y verificación del proxy con UID 101. |
| IA-14 | ¿Cómo documentar las decisiones de despliegue? | Orientación para elaborar ADR, diagramas y relacionarlos con los atributos de calidad. | Documentación arquitectónica. |
| IA-15 | ¿Cómo organizar las evidencias y el README? | Propuesta de estructura para resultados, comandos y limitaciones. | Documentación final del despliegue. |

## 3. Errores y correcciones durante el desarrollo

| Problema identificado | Corrección aplicada o resultado |
|---|---|
| Docker no estaba disponible inicialmente. | Se inició Docker Desktop y se verificó su funcionamiento. |
| Las réplicas de la API devolvían resultados inconsistentes. | Se incorporó PostgreSQL como almacenamiento compartido. |
| Las conexiones internas utilizaban localhost. | Se utilizaron nombres de servicios dentro de la red Docker. |
| Se propuso detener una réplica utilizando un nombre de servicio incorrecto. | Se corrigió el comando utilizando el nombre específico del contenedor. |
| Se duplicó el bloque healthcheck dentro de PostgreSQL. | Se trasladó el segundo healthcheck al servicio proxy. |
| Los intentos de finalizar el proceso principal no provocaron un reinicio automático. | Se registró el resultado como prueba no concluyente. |
| Algunos servicios mantienen estado en memoria. | Se decidió no replicarlos y documentar esta limitación. |

## 4. Validación de las respuestas

Las orientaciones proporcionadas por la inteligencia artificial fueron contrastadas mediante la ejecución de comandos, revisión de registros, consultas SQL y pruebas funcionales desde el navegador.

Las capturas almacenadas en el directorio de evidencias corresponden a resultados obtenidos durante la ejecución del sistema.

Las pruebas que no pudieron completarse satisfactoriamente se registraron como limitaciones, evitando presentar resultados no comprobados.

## 5. Responsabilidad sobre el trabajo

La inteligencia artificial se utilizó como herramienta de asistencia técnica para analizar errores, proponer configuraciones, generar borradores de código y apoyar la elaboración de documentación.

La revisión, ejecución, integración y validación de las soluciones fueron realizadas por el responsable de la práctica.

La herramienta de inteligencia artificial no se considera autora del proyecto ni sustituye la responsabilidad académica sobre las decisiones y resultados presentados.

## 6. Reflexión

El uso de inteligencia artificial facilitó la identificación de problemas relacionados con el despliegue, la comunicación entre contenedores y la consistencia de los datos.

Sin embargo, algunas propuestas necesitaron correcciones y validaciones adicionales. Esto demuestra la importancia de comprobar experimentalmente las respuestas antes de incorporarlas al sistema.

El aprendizaje principal fue comprender que replicar un servicio no garantiza por sí solo la consistencia ni la disponibilidad, y que la gestión del estado y los mecanismos de comunicación condicionan las decisiones de despliegue.