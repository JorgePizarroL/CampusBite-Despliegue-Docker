import os
import json
import uuid
import threading
import time
import psycopg2

from contextlib import closing
from psycopg2.extras import Json, RealDictCursor
from flask import Flask, request, jsonify
from flask_cors import CORS
from kafka import KafkaProducer, KafkaConsumer

app = Flask(__name__)
CORS(app)

# Configuracion de Kafka
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
PUERTO = int(os.getenv("PUERTO", "5000"))

TOPICO_PEDIDO_CREADO = "pedido-creado"
TOPICO_PEDIDO_LISTO = "pedido-listo"

# Configuracion de PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "campusbite")
POSTGRES_USER = os.getenv("POSTGRES_USER", "campusbite")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")


def conectar_db():
    return psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        connect_timeout=5
    )


def inicializar_db():
    while True:
        try:
            with closing(conectar_db()) as conexion:
                with conexion:
                    with conexion.cursor() as cursor:

                        # Evita que las replicas inicialicen
                        # las tablas simultaneamente.
                        cursor.execute(
                            "SELECT pg_advisory_xact_lock(1001)"
                        )

                        cursor.execute("""
                            CREATE TABLE IF NOT EXISTS pedidos (
                                id VARCHAR(40) PRIMARY KEY,
                                idempotency_key TEXT UNIQUE NOT NULL,
                                estudiante TEXT NOT NULL,
                                items JSONB NOT NULL,
                                total DOUBLE PRECISION NOT NULL,
                                estado VARCHAR(30) NOT NULL
                            )
                        """)

                        cursor.execute("""
                            CREATE TABLE IF NOT EXISTS eventos_pendientes (
                                pedido_id VARCHAR(40) PRIMARY KEY
                                    REFERENCES pedidos(id),
                                evento JSONB NOT NULL
                            )
                        """)

            print("[API-PEDIDOS] PostgreSQL inicializado.")
            return

        except Exception as e:
            print(f"[API-PEDIDOS] Esperando PostgreSQL... ({e})")
            time.sleep(3)


def crear_productor():
    while True:
        try:
            productor = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                acks="all",
                retries=3
            )

            print("[API-PEDIDOS] Productor Kafka conectado.")
            return productor

        except Exception as e:
            print(f"[API-PEDIDOS] Esperando Kafka... ({e})")
            time.sleep(3)


def publicar_eventos_pendientes():
    productor = crear_productor()

    while True:
        try:
            publicado = False

            with closing(conectar_db()) as conexion:
                with conexion:
                    with conexion.cursor(
                        cursor_factory=RealDictCursor
                    ) as cursor:

                        cursor.execute("""
                            SELECT pedido_id, evento
                            FROM eventos_pendientes
                            ORDER BY pedido_id
                            LIMIT 1
                            FOR UPDATE SKIP LOCKED
                        """)

                        pendiente = cursor.fetchone()

                        if pendiente:
                            productor.send(
                                TOPICO_PEDIDO_CREADO,
                                key=pendiente["pedido_id"].encode("utf-8"),
                                value=pendiente["evento"]
                            ).get(timeout=10)

                            cursor.execute("""
                                DELETE FROM eventos_pendientes
                                WHERE pedido_id = %s
                            """, (pendiente["pedido_id"],))

                            publicado = True

                            print(
                                "[API-PEDIDOS] Evento publicado -> "
                                f"{pendiente['pedido_id']}"
                            )

            if not publicado:
                time.sleep(0.5)

        except Exception as e:
            print(f"[API-PEDIDOS] Error publicando evento: {e}")
            time.sleep(3)


def escuchar_pedidos_listos():
    while True:
        consumer = None

        try:
            consumer = KafkaConsumer(
                TOPICO_PEDIDO_LISTO,
                bootstrap_servers=KAFKA_BROKER,
                group_id="grupo-api-pedidos",
                auto_offset_reset="earliest",
                enable_auto_commit=False,
                value_deserializer=lambda m: json.loads(
                    m.decode("utf-8")
                )
            )

            print("[API-PEDIDOS] Escuchando pedido-listo...")

            for mensaje in consumer:
                evento = mensaje.value
                pedido_id = evento.get("id")

                with closing(conectar_db()) as conexion:
                    with conexion:
                        with conexion.cursor() as cursor:
                            cursor.execute("""
                                UPDATE pedidos
                                SET estado = 'LISTO'
                                WHERE id = %s
                            """, (pedido_id,))

                # Confirmar el mensaje despues de guardar
                # el cambio en PostgreSQL.
                consumer.commit()

                print(
                    f"[API-PEDIDOS] Estado procesado -> "
                    f"{pedido_id}: LISTO"
                )

        except Exception as e:
            print(f"[API-PEDIDOS] Error en consumidor: {e}")

        finally:
            if consumer is not None:
                consumer.close()

        time.sleep(3)


@app.route("/pedidos", methods=["POST"])
def crear_pedido():

    idempotency_key = request.headers.get("Idempotency-Key")

    if not idempotency_key:
        return jsonify({
            "error": "La cabecera 'Idempotency-Key' es obligatoria"
        }), 400

    try:
        with closing(conectar_db()) as conexion:
            with conexion:
                with conexion.cursor(
                    cursor_factory=RealDictCursor
                ) as cursor:

                    # Consultar si la solicitud ya fue procesada.
                    cursor.execute("""
                        SELECT id, estudiante, items, total, estado
                        FROM pedidos
                        WHERE idempotency_key = %s
                    """, (idempotency_key,))

                    existente = cursor.fetchone()

                    if existente:
                        return jsonify({
                            "mensaje": "Pedido ya procesado previamente (idempotencia aplicada)",
                            "duplicado": True,
                            "pedido": dict(existente)
                        }), 200

                    datos = request.get_json(silent=True) or {}

                    if not isinstance(datos, dict):
                        return jsonify({
                            "error": "Datos de entrada invalidos"
                        }), 400

                    estudiante = datos.get("estudiante")
                    items = datos.get("items")

                    if not estudiante or not items:
                        return jsonify({
                            "error": "Los campos 'estudiante' e 'items' son obligatorios"
                        }), 400

                    try:
                        total = float(datos.get("total", 0.0))
                    except (ValueError, TypeError):
                        return jsonify({
                            "error": "El total debe ser numerico"
                        }), 400

                    pedido_id = f"PED-{uuid.uuid4().hex.upper()}"

                    nuevo_pedido = {
                        "id": pedido_id,
                        "estudiante": estudiante,
                        "items": items,
                        "total": total,
                        "estado": "EN_PREPARACION"
                    }

                    cursor.execute("""
                        INSERT INTO pedidos (
                            id,
                            idempotency_key,
                            estudiante,
                            items,
                            total,
                            estado
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (idempotency_key)
                        DO NOTHING
                        RETURNING id
                    """, (
                        pedido_id,
                        idempotency_key,
                        estudiante,
                        Json(items),
                        total,
                        "EN_PREPARACION"
                    ))

                    insertado = cursor.fetchone()

                    # Otra replica pudo registrar la misma
                    # solicitud simultaneamente.
                    if not insertado:
                        cursor.execute("""
                            SELECT id, estudiante, items, total, estado
                            FROM pedidos
                            WHERE idempotency_key = %s
                        """, (idempotency_key,))

                        existente = cursor.fetchone()

                        return jsonify({
                            "mensaje": "Pedido ya procesado previamente (idempotencia aplicada)",
                            "duplicado": True,
                            "pedido": dict(existente)
                        }), 200

                    # Guardar el evento en la misma transaccion.
                    cursor.execute("""
                        INSERT INTO eventos_pendientes (
                            pedido_id, evento
                        )
                        VALUES (%s, %s)
                    """, (
                        pedido_id,
                        Json(nuevo_pedido)
                    ))

        print(f"[API-PEDIDOS] Pedido persistido -> {pedido_id}")

        return jsonify({
            "mensaje": "Pedido creado exitosamente",
            "duplicado": False,
            "pedido": nuevo_pedido
        }), 201

    except psycopg2.Error as e:
        print(f"[API-PEDIDOS] Error PostgreSQL: {e}")

        return jsonify({
            "error": "Base de datos temporalmente no disponible"
        }), 503


@app.route("/pedidos/<pedido_id>", methods=["GET"])
def consultar_pedido(pedido_id):

    try:
        with closing(conectar_db()) as conexion:
            with conexion:
                with conexion.cursor(
                    cursor_factory=RealDictCursor
                ) as cursor:

                    cursor.execute("""
                        SELECT id, estudiante, items, total, estado
                        FROM pedidos
                        WHERE id = %s
                    """, (pedido_id,))

                    pedido = cursor.fetchone()

        if not pedido:
            return jsonify({
                "error": f"No se encontró el pedido {pedido_id}"
            }), 404

        return jsonify(dict(pedido)), 200

    except psycopg2.Error as e:
        print(f"[API-PEDIDOS] Error PostgreSQL: {e}")

        return jsonify({
            "error": "Base de datos temporalmente no disponible"
        }), 503


@app.route("/health", methods=["GET"])
def health():
    try:
        with closing(conectar_db()) as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT 1")

        return jsonify({
            "status": "ok",
            "database": "connected"
        }), 200

    except psycopg2.Error:
        return jsonify({
            "status": "unavailable",
            "database": "disconnected"
        }), 503


if __name__ == "__main__":

    inicializar_db()

    threading.Thread(
        target=publicar_eventos_pendientes,
        daemon=True
    ).start()

    threading.Thread(
        target=escuchar_pedidos_listos,
        daemon=True
    ).start()

    app.run(
        host="0.0.0.0",
        port=PUERTO,
        debug=False
    )