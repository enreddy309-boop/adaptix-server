import requests
from app.schemas import PredictionRequest


# ============================================================
# ML Service Configuration
# ============================================================

ML_SERVICE_URL = "http://localhost:9000/predict"


# ============================================================
# Send Telemetry to ML Service
# ============================================================

def send_to_ml(data: list[PredictionRequest]):

    print("\n===================================")
    print("Sending Telemetry to ML Service")
    print("===================================")

    try:

        # Send telemetry data to ML service
        response = requests.post(

            ML_SERVICE_URL,

            json=[item.model_dump() for item in data],

            timeout=5
        )


        # Raise exception if ML service
        # returns HTTP 4xx or 5xx
        response.raise_for_status()


        # Convert ML response to JSON
        prediction = response.json()


        print("ML prediction received:")

        print(prediction)


        return prediction


    except requests.exceptions.Timeout:

        print(
            "ERROR: ML service request timed out."
        )

        return None


    except requests.exceptions.ConnectionError:

        print(
            "ERROR: Could not connect to ML service."
        )

        return None


    except requests.exceptions.RequestException as e:

        print(
            "ERROR: ML service request failed:",
            e
        )

        return None