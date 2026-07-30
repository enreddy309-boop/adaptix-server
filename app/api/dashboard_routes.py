from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    Machine,
    Telemetry,
    AiAssessment
)
from app.schemas import (
    DashboardOverview,
    MachineOverview,
    ProductionSummary,
    AccumulationSummary,
    DashboardAlert,
    DashboardInsight
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/overview", response_model=DashboardOverview)
def get_dashboard_overview(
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

    running_machines = (
        db.query(Machine)
        .filter(
            Machine.is_active == True
        )
        .count()
    )

    if not assessments:

        return DashboardOverview(
            runningMachines=running_machines,
            currentThroughput=0,
            activeAlerts=0,
            accumulationRisk="LOW",
            overallHealth=0,
            productionStatus="STABLE",
            accumulationStatus="STABLE",
            rpm_reduction=0
        )

    overall_health = int(
        sum(
            a.machine_condition_index
            for a in assessments
        ) / len(assessments)
    )

    max_risk = max(
        a.accumulation_risk_percent
        for a in assessments
    )
    assessment = max(
    assessments,
    key=lambda a: a.rpm_reduction
    )

    machine_id = assessment.machine_id
    rpm_reduction = assessment.rpm_reduction

    active_alerts = sum(
        1
        for a in assessments
        if a.machine_health_alert_message
        or a.accumulation_alert_message
    )

    latest_tp = (
        db.query(
            func.avg(
                Telemetry.processing_rate
            )
        )
        .scalar()
    )

    return DashboardOverview(
        runningMachines=running_machines,
        currentThroughput=int(latest_tp or 0),
        activeAlerts=active_alerts,
        accumulationRisk=(
            "HIGH"
            if max_risk >= 75
            else "LOW"
        ),
        overallHealth=overall_health,
        productionStatus="STABLE",
        accumulationStatus=(
            "WARNING"
            if max_risk >= 75
            else "STABLE"
        ),
        rpm_reduction=rpm_reduction,
        machine_id= machine_id
    )

@router.get(
    "/machine-overview",
    response_model=List[MachineOverview]
)
def get_machine_overview(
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

        score = (
            assessment.machine_condition_index
        )

        if score >= 80:
            status = "HEALTHY"
        elif score >= 50:
            status = "WARNING"
        else:
            status = "CRITICAL"

        risk = (
            "HIGH"
            if assessment.accumulation_risk_percent >= 75
            else (
                "MEDIUM"
                if assessment.accumulation_risk_percent >= 40
                else "LOW"
            )
        )

        result.append(
            MachineOverview(
                id=machine.id,
                machine=machine.machine_name,
                healthScore=int(score),
                accumulationRisk=risk,
                status=status
            )
        )

    return result


from datetime import date
from sqlalchemy import func

from datetime import date
from sqlalchemy import func


@router.get(
    "/production-summary",
    response_model=ProductionSummary
)
def get_production_summary(
    db: Session = Depends(get_db)
):

    today = date.today()

    total = (
        db.query(
            func.sum(
                Telemetry.production_count
            )
        )
        .filter(
            func.date(
                Telemetry.timestamp
            ) == today
        )
        .scalar()
    ) or 0
    total=int(total or 0)

    accepted = int(total * 0.97)

    rejected = total - accepted

    return ProductionSummary(
        total=int(total),
        accepted=accepted,
        rejected=rejected
    )

@router.get(
    "/accumulation-summary",
    response_model=AccumulationSummary
)
def get_accumulation_summary(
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

        return AccumulationSummary(
            nextNode="N/A",
            risk=0,
            predictedIn="N/A"
        )

    top = max(
        assessments,
        key=lambda x:
        x.accumulation_risk_percent
    )

    machine = (
        db.query(Machine)
        .filter(
            Machine.id ==
            top.machine_id
        )
        .first()
    )

    return AccumulationSummary(
        nextNode=machine.machine_name,
        risk=round(
            top.accumulation_risk_percent
        ),
        predictedIn=
        f"{round(top.predicted_accumulation_time_hours)} hrs"
    )

@router.get(
    "/latest-alerts",
    response_model=List[DashboardAlert]
)
def get_latest_alerts(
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

    alerts = []
    machine_names={
        1:"Wire Drawing ",
        2:"Cold Heading ",
        3: "Thread Rolling "
    }

    for a in assessments:
        machine_name = machine_names.get(
            a.machine_id,
            "Unknown Machine " )

        if (
            a.machine_health_alert_severity in ["High" , "Critical"]
            and a.machine_health_alert_message
        ):

            alerts.append(
                DashboardAlert(
                    severity= a.machine_health_alert_severity,
                    message= f"{machine_name}{a.machine_health_alert_message}"
                )
            )

        if (
            a.accumulation_alert_severity in ["High" , "Critical"]
            and a.accumulation_alert_message
        ):

            alerts.append(
                DashboardAlert(
                    severity=
                    a.accumulation_alert_severity,
                    message=f"{a.accumulation_alert_message} at {machine_name}"
                )
            )

    return alerts

@router.get(
    "/top-insight",
    response_model=DashboardInsight
)
def get_top_insight(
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

        return DashboardInsight(
            message="No insights available."
        )

    return DashboardInsight(
        message=
        assessment.executive_summary
    )