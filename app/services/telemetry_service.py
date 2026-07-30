from datetime import datetime

from app.database import SessionLocal

from app.models import (
    Telemetry,
    AiAssessment,
    AiRootCause
)

from app.schemas import (
    TelemetryInput,
    PredictionRequest
)

from app.services.ml_service import send_to_ml


def process_telemetry(data: list[TelemetryInput]):

    db = SessionLocal()

    try:

        # telemetry_records = []
        prediction_requests = []

        # ==========================================
        # Store all telemetry rows
        # Build ML payload
        # ==========================================

        for machine in data:

            telemetry = Telemetry(
                machine_id=machine.machine_id,
                timestamp=datetime.now(),
                temperature=machine.temperature,
                vibration=machine.vibration,
                rpm=machine.rpm,
                current=machine.current,
                production_count=machine.production_count,
                queue_length=machine.queue_length,
                processing_rate=machine.processing_rate
            )

            db.add(telemetry)

            # telemetry_records.append(telemetry)

            prediction_requests.append(
                PredictionRequest(
                    Stage_Name=machine.machine_name,
                    Temp_Last=machine.temperature,
                    Vibration_Last=machine.vibration,
                    Current_Last=machine.current,
                    RPM_Last=machine.rpm,
                    Operating_Hours=machine.operating_hours,
                    Previous_Failure=machine.previous_failure,
                    Production_Last_Minute=machine.production_count,
                    Throughput=machine.processing_rate,
                    Queue_Length=machine.queue_length,
                    Queue_Growth=machine.queue_growth
                )
            )

        db.commit()

        # for telemetry in telemetry_records:
        #     db.refresh(telemetry)

        # ==========================================
        # Single ML call for all machines
        # ==========================================

        prediction_response = send_to_ml(prediction_requests)

        if not prediction_response:
            return None

        machine_predictions = prediction_response.get(
            "machine_predictions",
            []
        )

        speed_optimization = prediction_response.get(
            "speed_optimization",
            {}
        )
        speed_data = speed_optimization.get(
            "Speed_Optimization",
            {}
            )

        speed_reduction_map = {
            1: (
            speed_data.get("Wire_Drawing", {}).get("Current_RPM", 0)
            - speed_data.get("Wire_Drawing", {}).get("Recommended_RPM", 0)
            ),
            2: (
            speed_data.get("Cold_Heading", {}).get("Current_RPM", 0)
            - speed_data.get("Cold_Heading", {}).get("Recommended_RPM", 0)
            ),
            3: (
            speed_data.get("Thread_Rolling", {}).get("Current_RPM", 0)
            - speed_data.get("Thread_Rolling", {}).get("Recommended_RPM", 0)
            )
        }

        # ==========================================
        # Store assessments
        # ==========================================

        for machine, prediction_item in zip(
            data,
            machine_predictions
        ):

            result = prediction_item["prediction"]

            assessment = AiAssessment(
    machine_id=machine.machine_id,
    assessment_time=datetime.now(),

    machine_condition_index=
    result["Machine_Condition_Index"],

    remaining_useful_life_hours=
    result["Remaining_Useful_Life"],

    failure_probability_percent=
    result["Failure_Probability"],

    emergency_shutdown=
    result["Machine_Status"][
        "Emergency_Shutdown"
    ],

    accumulation_risk_percent=
    result["Accumulation_Risk"],

    predicted_accumulation_time_hours=
    result["Predicted_Accumulation_Time"],

    accumulation_status=
    result["Life_Cycle_Analysis"][
        "Accumulation_Status"
    ],

    machine_health_alert_severity=
    result["Machine_Health_Alert"][
        "Severity"
    ],

    machine_health_alert_message=
    result["Machine_Health_Alert"][
        "Message"
    ],

    machine_health_recommendation_priority=
    result[
        "Machine_Health_Recommendation"
    ][
        "Priority"
    ],

    rpm_reduction=
    speed_reduction_map.get(
        machine.machine_id,
        0
    ),

    machine_health_recommendation=
    result[
        "Machine_Health_Recommendation"
    ][
        "Action"
    ],

    accumulation_alert_severity=
    result[
        "Accumulation_Alert"
    ][
        "Severity"
    ],

    accumulation_alert_message=
    result[
        "Accumulation_Alert"
    ][
        "Message"
    ],

    accumulation_recommendation_priority=
    result[
        "Accumulation_Recommendation"
    ][
        "Priority"
    ],

    accumulation_recommendation=
    result[
        "Accumulation_Recommendation"
    ][
        "Action"
    ],

    confidence_percent=
    result[
        "AI_Summary"
    ][
        "Confidence_Percent"
    ],

    executive_summary=
    result[
        "Insights"
    ][
        "Executive_Summary"
    ]
)

            db.add(assessment)
            db.commit()
            db.refresh(assessment)

            # Store root causes

            root_causes = (
                result.get(
                    "Root_Cause_Analysis",
                    {}
                ).get(
                    "Detected_Issues",
                    []
                )
            )

            for cause in root_causes:

                root_cause = AiRootCause(
                    assessment_id=assessment.id,
                    parameter_name=cause["Parameter"],
                    impact_percent=cause["Impact"]
                )

                db.add(root_cause)

            db.commit()

        return prediction_response

    except Exception as e:

        db.rollback()

        print(
            "ERROR: Failed to process telemetry:",
            e
        )

        return None

    finally:

        db.close()