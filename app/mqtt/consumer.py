import json

from awscrt import mqtt
from awsiot import mqtt_connection_builder
from app.schemas import TelemetryInput

from app.services.telemetry_service import process_telemetry


# ============================================================
# AWS IoT Core Configuration
# ============================================================

AWS_IOT_ENDPOINT = "ao56eq2b3stk1-ats.iot.us-east-1.amazonaws.com"

CLIENT_ID = "adaptix_fastapi"

MQTT_TOPIC = "adaptix/pub"

PATH_TO_CERTIFICATE = "./app/certs/fastapi-certificate.pem.crt"
PATH_TO_PRIVATE_KEY = "./app/certs/fastapi-private.pem.key"
PATH_TO_AMAZON_ROOT_CA_1 = "./app/certs/AmazonRootCA1.pem"


# Global MQTT connection
mqtt_connection = None


# ============================================================
# MQTT Message Callback
# ============================================================

def on_message_received(topic, payload, **kwargs):

    print("\n===================================")
    print("Message received from AWS IoT Core")
    print("===================================")

    print("Topic:", topic)

    try:

        # Payload received from AWS IoT is bytes.
        # Convert it to string and then JSON.
        data = json.loads(payload.decode("utf-8"))
        telemetry_list = [TelemetryInput(**machine_data)
                          for machine_data in data ]

        print("Telemetry received:")
        print(data)

        # Pass telemetry to service layer
        process_telemetry(telemetry_list)
 
    except json.JSONDecodeError:

        print("ERROR: Received payload is not valid JSON")

    except Exception as e:

        print("ERROR: Failed to process telemetry:", e)


# ============================================================
# Start MQTT Consumer
# ============================================================

def start_mqtt_consumer():

    global mqtt_connection

    print("Connecting FastAPI to AWS IoT Core...")

    mqtt_connection = mqtt_connection_builder.mtls_from_path(

        endpoint=AWS_IOT_ENDPOINT,

        cert_filepath=PATH_TO_CERTIFICATE,

        pri_key_filepath=PATH_TO_PRIVATE_KEY,

        ca_filepath=PATH_TO_AMAZON_ROOT_CA_1,

        client_id=CLIENT_ID,

        clean_session=False,

        keep_alive_secs=30
    )

    # Connect to AWS IoT Core
    connect_future = mqtt_connection.connect()

    connect_future.result()

    print("FastAPI connected to AWS IoT Core!")

    # Subscribe to telemetry topic
    print("Subscribing to:", MQTT_TOPIC)

    subscribe_future, packet_id = mqtt_connection.subscribe(

        topic=MQTT_TOPIC,

        qos=mqtt.QoS.AT_LEAST_ONCE,

        callback=on_message_received
    )

    subscribe_future.result()

    print("Successfully subscribed to:", MQTT_TOPIC)


# ============================================================
# Stop MQTT Consumer
# ============================================================

def stop_mqtt_consumer():

    global mqtt_connection

    if mqtt_connection is not None:

        print("Disconnecting from AWS IoT Core...")

        disconnect_future = mqtt_connection.disconnect()

        disconnect_future.result()

        print("FastAPI disconnected from AWS IoT Core.")





# import json
# from contextlib import asynccontextmanager

# from fastapi import FastAPI

# from awscrt import mqtt
# from awsiot import mqtt_connection_builder


# # ============================================================
# # AWS IoT Core Configuration
# # ============================================================

# AWS_IOT_ENDPOINT = "ao56eq2b3stk1-ats.iot.us-east-1.amazonaws.com"

# CLIENT_ID = "adaptix_fastapi"

# MQTT_TOPIC = "adaptix/pub"

# PATH_TO_CERTIFICATE = "./certs/fastapi-certificate.pem.crt"
# PATH_TO_PRIVATE_KEY = "./certs/fastapi-private.pem.key"
# PATH_TO_AMAZON_ROOT_CA_1 = "./certs/AmazonRootCA1.pem"


# # ============================================================
# # MQTT Message Handler
# # ============================================================

# def on_message_received(topic, payload, **kwargs):

#     print("\n===================================")
#     print("Message received from AWS IoT Core")
#     print("===================================")

#     print("Topic:", topic)

#     print("Raw Payload:")
#     print(payload)

#     try:

#         data = json.loads(payload)

#         print("\nParsed Telemetry:")

#         print("Machine ID:", data.get("machine_id"))
#         print("Temperature:", data.get("temperature"))
#         print("Vibration:", data.get("vibration"))
#         print("RPM:", data.get("rpm"))
#         print("Current:", data.get("current"))
#         print("Production Count:", data.get("production_count"))

#     except json.JSONDecodeError:

#         print("Payload is not valid JSON")


# # ============================================================
# # Create MQTT Connection
# # ============================================================

# mqtt_connection = mqtt_connection_builder.mtls_from_path(

#     endpoint=AWS_IOT_ENDPOINT,

#     cert_filepath=PATH_TO_CERTIFICATE,

#     pri_key_filepath=PATH_TO_PRIVATE_KEY,

#     ca_filepath=PATH_TO_AMAZON_ROOT_CA_1,

#     client_id=CLIENT_ID,

#     clean_session=False,

#     keep_alive_secs=30
# )


# # ============================================================
# # FastAPI Startup
# # ============================================================

# @asynccontextmanager
# async def lifespan(app: FastAPI):

#     print("Connecting FastAPI to AWS IoT Core...")

#     connect_future = mqtt_connection.connect()

#     connect_future.result()

#     print("FastAPI connected to AWS IoT Core!")

#     print("Subscribing to:", MQTT_TOPIC)

#     subscribe_future, packet_id = mqtt_connection.subscribe(

#         topic=MQTT_TOPIC,

#         qos=mqtt.QoS.AT_LEAST_ONCE,

#         callback=on_message_received

#     )

#     subscribe_future.result()

#     print("Successfully subscribed to:", MQTT_TOPIC)

#     yield

#     print("Disconnecting FastAPI from AWS IoT Core...")

#     disconnect_future = mqtt_connection.disconnect()

#     disconnect_future.result()

#     print("FastAPI disconnected.")


# # ============================================================
# # FastAPI Application
# # ============================================================

# app = FastAPI(
#     title="ADAPTIX IoT Backend",
#     lifespan=lifespan
# )


# @app.get("/")
# def root():

#     return {
#         "status": "running",
#         "mqtt": "connected",
#         "topic": MQTT_TOPIC
#     }