from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    Machine,
    Telemetry,
    AiAssessment,
    AiRootCause
)
from app.schemas import (
    AccumulationOverviewDTO,
    QueueTrendDTO,
    RiskRankingDTO,
    LineStatusDTO,
    AccumulationAlertDTO,
    AccumulationRecommendationDTO,
    RootCauseDTO,
    HistoricalHotspotDTO,
    TopInsightDTO,
    ActionDTO
)

router = APIRouter(prefix="/accumulation", tags=["Accumulation"])

@router.get("/overview", response_model=AccumulationOverviewDTO)
def get_accumulation_overview(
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
        return AccumulationOverviewDTO(
            nextNode="N/A",
            stationName="N/A",
            riskLevel=0,
            predictedTime="N/A",
            confidence=0,
            queueGrowth=0,
            potentialLoss=0
        )

    top = max(
        assessments,
        key=lambda x:
        x.accumulation_risk_percent
    )

    machine = (
        db.query(Machine)
        .filter(
            Machine.id == top.machine_id
        )
        .first()
    )

    return AccumulationOverviewDTO(
        nextNode=machine.machine_name,
        stationName=machine.machine_name,
        riskLevel=round(
            top.accumulation_risk_percent
        ),
        predictedTime=
        f"{round(top.predicted_accumulation_time_hours,1)} hrs",
        confidence=round(
            top.confidence_percent
        ),
        queueGrowth=0,
        potentialLoss=0
    )


@router.get("/queue-trend", response_model=List[QueueTrendDTO])
def get_queue_trend(db: Session = Depends(get_db)):
    now = datetime.now()
    current_hour = now.replace(minute=0, second=0, microsecond=0)
    start_datetime = current_hour - timedelta(hours=4)

    records = (
        db.query(
            func.hour(Telemetry.timestamp).label("hour"),
            Telemetry.machine_id,
            func.avg(Telemetry.queue_length).label("avg_queue")
        )
        .filter(
            Telemetry.timestamp >= start_datetime,
            Telemetry.timestamp <= now
        )
        .group_by(func.hour(Telemetry.timestamp), Telemetry.machine_id)
        .all()
    )

    data_by_hour = {}
    for r in records:
        h = int(r.hour)
        if h not in data_by_hour:
            data_by_hour[h] = {}
        data_by_hour[h][str(r.machine_id)] = int(round(r.avg_queue or 0))

    result = []
    for offset in range(5):
        hour_dt = start_datetime + timedelta(hours=offset)
        h_num = hour_dt.hour
        m_map = data_by_hour.get(h_num, {})

        node1_val = m_map.get("1",0)
        node2_val = m_map.get("2", 0)
        node3_val = m_map.get("3", 0)

        result.append(
            QueueTrendDTO(
                time=hour_dt.strftime("%H:00"),
                node1=node1_val,
                node2=node2_val,
                node3=node3_val
            )
        )
    return result

@router.get(
    "/risk-ranking",
    response_model=List[RiskRankingDTO]
)
def get_risk_ranking(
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

        result.append(
            RiskRankingDTO(
                node=machine.machine_name,
                risk=round(
                    assessment.accumulation_risk_percent
                ),
                predictedIn=
                f"{round(assessment.predicted_accumulation_time_hours,1)} hrs"
            )
        )

    result.sort(
        key=lambda x: x.risk,
        reverse=True
    )

    return result

@router.get(
    "/line-status",
    response_model=List[LineStatusDTO]
)
def get_line_status(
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

        risk = (
            assessment.accumulation_risk_percent
        )

        if risk >= 70:
            status = "critical"
        elif risk >= 40:
            status = "warning"
        else:
            status = "healthy"

        result.append(
            LineStatusDTO(
                name=machine.machine_name,
                status=status
            )
        )

    return result

@router.get(
    "/alerts",
    response_model=List[AccumulationAlertDTO]
)
def get_accumulation_alerts(
    db: Session = Depends(get_db)
):

    machine_names = {
        1: "Wire Drawing",
        2: "Cold Heading",
        3: "Thread Rolling"
    }

    assessments = (
        db.query(AiAssessment)
        .order_by(
            AiAssessment.assessment_time.desc()
        )
        .limit(3)
        .all()
    )

    return [
        AccumulationAlertDTO(
            severity=a.accumulation_alert_severity,
            message=(
                f"{a.accumulation_alert_message} "
                f"({machine_names.get(a.machine_id, 'Unknown Machine')})"
            )
        )
        for a in assessments
        if a.accumulation_alert_severity in ["High", "Critical"]
    ]

@router.get(
    "/recommendations",
    response_model=List[
        AccumulationRecommendationDTO
    ]
)
def get_accumulation_recommendations(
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
        AccumulationRecommendationDTO(
            message=
            a.accumulation_recommendation
        )
        for a in assessments
    ]

@router.get(
    "/root-cause",
    response_model=List[RootCauseDTO]
)
def get_root_cause(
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

        causes = (
            db.query(AiRootCause)
            .filter(
                AiRootCause.assessment_id
                == assessment.id
            )
            .all()
        )

        for cause in causes:

            result.append(
                RootCauseDTO(
                    machine=
                    machine.machine_name,

                    parameter=
                    cause.parameter_name,

                    impact=
                    round(
                        cause.impact_percent
                    )
                )
            )

    return result

@router.get(
    "/hotspots",
    response_model=List[HistoricalHotspotDTO]
)
def get_hotspots(
    db: Session = Depends(get_db)
):

    records = (
        db.query(
            Machine.machine_name,
            func.count(
                AiAssessment.id
            ).label("events")
        )
        .join(
            Machine,
            Machine.id ==
            AiAssessment.machine_id
        )
        .filter(
            AiAssessment.accumulation_risk_percent >= 75
        )
        .group_by(
            Machine.id,
            Machine.machine_name
        )
        .order_by(
            func.count(
                AiAssessment.id
            ).desc()
        )
        .all()
    )

    return [
        HistoricalHotspotDTO(
            machine=r.machine_name,
            events=int(r.events)
        )
        for r in records
    ]
@router.get(
    "/insight",
    response_model=TopInsightDTO
)
def get_accumulation_insight(
    db: Session = Depends(get_db)
):

    assessment = (
        db.query(AiAssessment)
        .order_by(
            AiAssessment.accumulation_risk_percent.desc()
        )
        .first()
    )

    if not assessment:
        return TopInsightDTO(
            message="No insights available."
        )

    return TopInsightDTO(
        message=assessment.executive_summary
    )

# @router.get("/actions/alerts", response_model=List[ActionDTO])
# def get_accumulation_action_alerts(db: Session = Depends(get_db)):
#     actions = (
#         db.query(Action)
#         .filter(
#             Action.category == "accumulation",
#             Action.action_type == "ALERT",
#             Action.status == "ACTIVE"
#         )
#         .order_by(Action.created_at.desc())
#         .all()
#     )
#     return [
#         ActionDTO(
#             id=a.id,
#             actionType=a.action_type,
#             category=a.category,
#             severity=a.severity,
#             machineId=a.machine_id,
#             title=a.title,
#             message=a.message,
#             status=a.status,
#             createdAt=a.created_at.strftime("%Y-%m-%dT%H:%M:%SZ") if a.created_at else "",
#             expiresAt=a.expires_at.strftime("%Y-%m-%dT%H:%M:%SZ") if a.expires_at else None
#         )
#         for a in actions
#     ]

# @router.get("/actions/recommendations", response_model=List[ActionDTO])
# def get_accumulation_action_recommendations(db: Session = Depends(get_db)):
#     actions = (
#         db.query(Action)
#         .filter(
#             Action.category == "accumulation",
#             Action.action_type == "RECOMMENDATION",
#             Action.status == "ACTIVE"
#         )
#         .order_by(Action.created_at.desc())
#         .all()
#     )
#     return [
#         ActionDTO(
#             id=a.id,
#             actionType=a.action_type,
#             category=a.category,
#             severity=a.severity,
#             machineId=a.machine_id,
#             title=a.title,
#             message=a.message,
#             status=a.status,
#             createdAt=a.created_at.strftime("%Y-%m-%dT%H:%M:%SZ") if a.created_at else "",
#             expiresAt=a.expires_at.strftime("%Y-%m-%dT%H:%M:%SZ") if a.expires_at else None
#         )
#         for a in actions
#     ]