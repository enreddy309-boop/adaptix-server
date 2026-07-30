from typing import List

from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.models import (
    Machine,
    AiAssessment,
    AiRootCause
)

from app.schemas import (
    InsightSummaryDTO,
    MachineAssessmentDTO,
    RootCauseDTO,
    InsightAlertDTO,
    InsightRecommendationDTO
)

router = APIRouter(
    prefix="/insights",
    tags=["Insights"]
)


@router.get(
    "/alerts",
    response_model=List[
        InsightAlertDTO
    ]
)
def get_insight_alerts(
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

        if assessment.machine_health_alert_message:

            result.append(
                InsightAlertDTO(
                    severity=
                    assessment.machine_health_alert_severity,

                    title="Machine Health",

                    message=
                    assessment.machine_health_alert_message,

                    time="Now"
                )
            )

        if assessment.accumulation_alert_message:

            result.append(
                InsightAlertDTO(
                    severity=
                    assessment.accumulation_alert_severity,

                    title="Accumulation",

                    message=
                    assessment.accumulation_alert_message,

                    time="Now"
                )
            )

    return result

@router.get(
    "/recommendations",
    response_model=List[
        InsightRecommendationDTO
    ]
)
def get_insight_recommendations(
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

        if assessment.machine_health_recommendation:

            result.append(
                InsightRecommendationDTO(
                    title=
                    "Machine Health",

                    description=
                    assessment.machine_health_recommendation
                )
            )

        if assessment.accumulation_recommendation:

            result.append(
                InsightRecommendationDTO(
                    title=
                    "Accumulation",

                    description=
                    assessment.accumulation_recommendation
                )
            )

    return result

@router.get(
    "/summary",
    response_model=InsightSummaryDTO
)
def get_summary(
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
        return InsightSummaryDTO(
            overallHealth=0,
            atRiskMachines=0,
            averageRul=0,
            topRiskMachine="N/A",
            executiveSummary="No data available",
            confidence=0
        )

    overall_health = int(
        sum(
            a.machine_condition_index
            for a in assessments
        ) / len(assessments)
    )

    average_rul = int(
        sum(
            a.remaining_useful_life_hours
            for a in assessments
        ) / len(assessments)
    )

    at_risk = sum(
        1
        for a in assessments
        if a.machine_condition_index < 80
    )

    highest = max(
        assessments,
        key=lambda x:
        x.accumulation_risk_percent
    )

    machine = (
        db.query(Machine)
        .filter(
            Machine.id ==
            highest.machine_id
        )
        .first()
    )

    return InsightSummaryDTO(
        overallHealth=overall_health,
        atRiskMachines=at_risk,
        averageRul=average_rul,
        topRiskMachine=machine.machine_name,
        executiveSummary=
        highest.executive_summary,
        confidence=
        highest.confidence_percent
    )

@router.get(
    "/assessments",
    response_model=List[
        MachineAssessmentDTO
    ]
)
def get_assessments(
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

        result.append(
            MachineAssessmentDTO(
                machineName=
                machine.machine_name,

                healthScore=
                assessment.machine_condition_index,

                failureProbability=
                assessment.failure_probability_percent,

                rul=
                assessment.remaining_useful_life_hours,

                accumulationRisk=
                assessment.accumulation_risk_percent,

                confidence=
                assessment.confidence_percent,

                status=status
            )
        )

    return result

@router.get(
    "/root-causes",
    response_model=List[
        RootCauseDTO
    ]
)
def get_root_causes(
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
                    cause.impact_percent
                )
            )

    return result