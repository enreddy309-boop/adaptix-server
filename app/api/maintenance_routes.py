from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Machine,
    Parameter,
    Telemetry,
    AiAssessment,
    AiRootCause
)
from app.schemas import (
    DashboardKpis,
    MachineDTO,
    ParameterDTO,
    MachineSummaryDTO,
    TrendDataDTO,
    UpcomingMaintenanceDTO,
    MaintenanceHistoryDTO,
    ActionDTO,
)

import random


router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"]
)


# ============================================================
# 1. MAINTENANCE DASHBOARD
# ============================================================

@router.get(
    "/dashboard",
    response_model=DashboardKpis
)
def get_maintenance_dashboard(
    db: Session = Depends(get_db)
):

    assessments = (
        db.query(AiAssessment)
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .limit(3)
        .all()
    )

    if not assessments:
        return DashboardKpis(
            overallHealth=0,
            healthyMachines=0,
            totalMachines=0,
            atRisk=0,
            upcomingMaintenance=0
        )

    total_machines = len(assessments)

    overall_health = int(
        sum(
            a.machine_condition_index
            for a in assessments
        ) / total_machines
    )

    healthy = sum(
        1
        for a in assessments
        if a.machine_condition_index >= 80
    )

    at_risk = total_machines - healthy

    upcoming = sum(
        1
        for a in assessments
        if a.remaining_useful_life_hours < 500
    )

    return DashboardKpis(
        overallHealth=overall_health,
        healthyMachines=healthy,
        totalMachines=total_machines,
        atRisk=at_risk,
        upcomingMaintenance=upcoming
    )


# ============================================================
# 2. GET ALL MACHINES
# ============================================================

@router.get(
    "/machines",
    response_model=List[MachineDTO]
)
def get_machines(
    db: Session = Depends(get_db)
):
    """
    Returns all machines registered in the factory.
    """

    machines = (
        db.query(Machine)
        .order_by(Machine.id.asc())
        .all()
    )

    return [
        MachineDTO(
            machineCode=machine.machine_code,
            machineName=machine.machine_name
        )
        for machine in machines
    ]


# ============================================================
# 3. GET ALL PARAMETERS
# ============================================================

@router.get(
    "/parameters",
    response_model=List[ParameterDTO]
)
def get_parameters(
    db: Session = Depends(get_db)
):
    """
    Returns all telemetry parameters available
    for maintenance monitoring.
    """

    parameters = (
        db.query(Parameter)
        .order_by(Parameter.id.asc())
        .all()
    )

    return [
        ParameterDTO(
            parameterCode=parameter.parameter_code,
            parameterName=parameter.parameter_name
        )
        for parameter in parameters
    ]


# ============================================================
# 4. GET MACHINE SUMMARY
# ============================================================

@router.get(
    "/machine/{machineId}",
    response_model=MachineSummaryDTO
)
def get_machine_summary(
    machineId: str,
    db: Session = Depends(get_db)
):

    machine = (
        db.query(Machine)
        .filter(
            Machine.machine_code == machineId
        )
        .first()
    )

    if not machine:
        raise HTTPException(
            status_code=404,
            detail="Machine not found"
        )

    assessment = (
        db.query(AiAssessment)
        .filter(
            AiAssessment.machine_id
            == machine.id
        )
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .first()
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    score = assessment.machine_condition_index

    if score >= 80:
        status = "HEALTHY"
    elif score >= 50:
        status = "WARNING"
    else:
        status = "CRITICAL"

    return MachineSummaryDTO(
        machineName=machine.machine_name,
        healthScore=int(score),
        status=status
    )

# ============================================================
# 5. MAINTENANCE TELEMETRY TREND
# ============================================================

@router.get(
    "/trend",
    response_model=List[TrendDataDTO]
)
def get_maintenance_trend(
    machineId: str = Query(...),
    parameter: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Returns the last 5 hours of telemetry data.

    Data is aggregated hour-wise.

    Example:

    /maintenance/trend?machineId=WD001&parameter=temperature

    Supported parameters:
    - temperature
    - vibration
    - rpm
    - current

    The response always contains 5 hourly points.

    If no telemetry exists for a particular hour,
    zero values are returned for that hour.
    """

    # --------------------------------------------------------
    # Validate parameter
    # --------------------------------------------------------
    machineId=machineId[-1]

    allowed_parameters = {
        "temperature": Telemetry.temperature,
        "vibration": Telemetry.vibration,
        "rpm": Telemetry.rpm,
        "current": Telemetry.current,
    }

    parameter = parameter.lower()

    if parameter not in allowed_parameters:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid parameter. Supported parameters: "
                "temperature, vibration, rpm, current"
            )
        )

    selected_column = allowed_parameters[parameter]

    # --------------------------------------------------------
    # Current time
    # --------------------------------------------------------

    now = datetime.now()

    # Current hour
    current_hour = now.replace(
        minute=0,
        second=0,
        microsecond=0
    )

    # We need the current hour + previous 4 hours
    start_datetime = current_hour - timedelta(hours=4)

    # --------------------------------------------------------
    # Query telemetry
    #
    # Example:
    #
    # 08:00 -> 5 records
    # 09:00 -> 8 records
    # 10:00 -> 8 records
    #
    # API returns average for each hour.
    # --------------------------------------------------------

    records = (
        db.query(
            func.hour(
                Telemetry.timestamp
            ).label("hour"),

            func.avg(
                selected_column
            ).label("value")
        )
        .filter(
            Telemetry.machine_id == machineId,
            Telemetry.timestamp >= start_datetime,
            Telemetry.timestamp <= now
        )
        .group_by(
            func.hour(
                Telemetry.timestamp
            )
        )
        .order_by(
            func.hour(
                Telemetry.timestamp
            )
        )
        .all()
    )

    # --------------------------------------------------------
    # Convert database records into dictionary
    #
    # Example:
    #
    # {
    #     8: 72.4,
    #     9: 74.2,
    #     11: 78.5
    # }
    #
    # Hour 10 is missing.
    # It will later be returned as 0.
    # --------------------------------------------------------

    hourly_data = {}

    for record in records:

        hourly_data[int(record.hour)] = float(
            record.value or 0
        )

    # --------------------------------------------------------
    # Generate exactly 5 hours
    #
    # Example if current hour = 13:
    #
    # 09:00
    # 10:00
    # 11:00
    # 12:00
    # 13:00
    #
    # Missing hours = 0
    # --------------------------------------------------------

    result = []

    for offset in range(5):

        hour_datetime = (
            start_datetime
            + timedelta(hours=offset)
        )

        hour_number = hour_datetime.hour

        value = hourly_data.get(
            hour_number,
            0
        )

        result.append(
            TrendDataDTO(
                time=hour_datetime.strftime(
                    "%H:00"
                ),
                value=value
            )
        )

    return result


# ============================================================
# 6. UPCOMING MAINTENANCE
# ============================================================



ACTIVITIES = [
    "Bearing Inspection",
    "Lubrication",
    "Motor Alignment",
    "Roller Calibration",
    "Belt Replacement"
]


@router.get(
    "/upcoming",
    response_model=List[UpcomingMaintenanceDTO]
)
def get_upcoming_maintenance(
    db: Session = Depends(get_db)
):

    assessments = (
        db.query(AiAssessment)
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .limit(3)
        .all()
    )

    result = []

    for assessment in assessments:

        machine = (
            db.query(Machine)
            .filter(
                Machine.id ==
                assessment.machine_id
            )
            .first()
        )

        due_date = (
            datetime.now()
            +
            timedelta(
                hours=assessment.remaining_useful_life_hours
            )
        )

        result.append(
            UpcomingMaintenanceDTO(
                id=assessment.id,
                machine=machine.machine_name,
                activity=random.choice(
                    ACTIVITIES
                ),
                dueDate=due_date.strftime(
                    "%Y-%m-%d"
                )
            )
        )

    return result

# ============================================================
# 7. MAINTENANCE HISTORY
# ============================================================

# @router.get(
#     "/history",
#     response_model=List[MaintenanceHistoryDTO]
# )
# def get_maintenance_history(
#     db: Session = Depends(get_db)
# ):
#     """
#     Returns completed maintenance history.

#     Data source:
#     maintenance_events

#     event_type = HISTORY
#     """

#     events = (
#         db.query(MaintenanceEvent)
#         .filter(
#             MaintenanceEvent.event_type == "HISTORY"
#         )
#         .order_by(
#             MaintenanceEvent.event_date.desc()
#         )
#         .all()
#     )

#     return [
#         MaintenanceHistoryDTO(
#             id=event.id,
#             machine=event.machine_name,
#             activity=event.activity,
#             date=event.event_date
#         )
#         for event in events
#     ]


# ============================================================
# 8. MAINTENANCE ACTIONS - ALERTS & RECOMMENDATIONS
# ============================================================

@router.get(
    "/root-causes/{machineId}"
)
def get_root_causes(
    machineId: str,
    db: Session = Depends(get_db)
):

    machine = (
        db.query(Machine)
        .filter(
            Machine.machine_code == machineId
        )
        .first()
    )

    if not machine:
        raise HTTPException(
            status_code=404,
            detail="Machine not found"
        )

    assessment = (
        db.query(AiAssessment)
        .filter(
            AiAssessment.machine_id
            == machine.id
        )
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .first()
    )

    if not assessment:
        return []

    causes = (
        db.query(AiRootCause)
        .filter(
            AiRootCause.assessment_id
            == assessment.id
        )
        .all()
    )

    return [
        {
            "parameter":
            c.parameter_name,
            "impact":
            c.impact_percent
        }
        for c in causes
    ]

@router.get("/recommendations")
def get_recommendations(
    db: Session = Depends(get_db)
):

    assessments = (
        db.query(AiAssessment)
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .limit(3)
        .all()
    )

    return [
        {
            "priority":
            a.machine_health_recommendation_priority,

            "action":
            a.machine_health_recommendation
        }
        for a in assessments
    ]