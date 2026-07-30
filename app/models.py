from sqlalchemy import (
     Column,
    Integer,
    BigInteger,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    ForeignKey,
)
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    username = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    last_login = Column(DateTime, nullable=True)

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    refresh_token = Column(String(1000), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, server_default=func.now())



class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    timestamp = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
        index=True
    )

    machine_id = Column(
        Integer,
        ForeignKey("machines.id"),
        nullable=False,
        index=True
    )

    temperature = Column(
        Float,
        nullable=False
    )

    vibration = Column(
        Float,
        nullable=False
    )

    rpm = Column(
        Float,
        nullable=False
    )

    current = Column(
        Float,
        nullable=False
    )

    production_count = Column(
        Integer,
        nullable=False
    )

    queue_length = Column(
        Integer,
        nullable=False
    )

    processing_rate = Column(
        Float,
        nullable=False
    )

    # machine = relationship(
    #     "Machine",
    #     backref="telemetry_records"
    # )

class Action(Base):
    __tablename__ = "actions"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    action_type = Column(String(50), nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    severity = Column(String(50), nullable=False, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default="ACTIVE", index=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    expires_at = Column(DateTime, nullable=True)

class ProductionRecord(Base):
    __tablename__ = "production_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    recorded_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    total = Column(Integer, nullable=False, default=0)
    accepted = Column(Integer, nullable=False, default=0)
    rejected = Column(Integer, nullable=False, default=0)
    throughput = Column(Integer, nullable=False)

class MaintenanceEvent(Base):
    __tablename__ = "maintenance_events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    machine_name = Column(String(255), nullable=False)
    activity = Column(String(255), nullable=False)
    event_type = Column(String(50), nullable=False) # 'UPCOMING' or 'HISTORY'
    event_date = Column(String(50), nullable=False) # e.g. "2026-08-01" or "2026-07-10"

class AccumulationPrediction(Base):
    __tablename__ = "accumulation_predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    next_node = Column(String(255), nullable=False)
    station_name = Column(String(255), nullable=False)
    risk_level = Column(Integer, nullable=False)
    predicted_time = Column(String(50), nullable=False)
    confidence = Column(Integer, nullable=False)
    queue_growth = Column(Integer, nullable=False)
    potential_loss = Column(Integer, nullable=False)

class QueueTrendRecord(Base):
    __tablename__ = "queue_trend_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    time_label = Column(String(50), nullable=False)
    node1 = Column(Integer, nullable=False)
    node2 = Column(Integer, nullable=False)
    node3 = Column(Integer, nullable=False)

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category = Column(String(50), nullable=False) # 'DASHBOARD', 'ACCUMULATION', 'INSIGHTS'
    severity = Column(String(50), nullable=False) # 'CRITICAL', 'WARNING', 'INFO'
    title = Column(String(255), nullable=True)
    message = Column(Text, nullable=False)
    time_label = Column(String(50), nullable=True) # e.g. "2 min ago"

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category = Column(String(50), nullable=False) # 'ACCUMULATION', 'INSIGHTS'
    priority = Column(String(50), nullable=True) # 'HIGH', 'MEDIUM', 'LOW'
    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    message = Column(Text, nullable=True)


class HistoricalHotspot(Base):
    __tablename__ = "historical_hotspots"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    machine = Column(String(255), nullable=False)
    events = Column(Integer, nullable=False)

class Insight(Base):
    __tablename__ = "insights"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category = Column(String(50), nullable=False) # 'DASHBOARD', 'ACCUMULATION'
    message = Column(Text, nullable=False)


class Machine(Base):
    __tablename__ = "machines"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    machine_code = Column(
        String(50),
        unique=True,
        nullable=False
    )

    machine_name = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


class Parameter(Base):
    __tablename__ = "parameters"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    parameter_code = Column(
        String(100),
        unique=True,
        nullable=False
    )

    parameter_name = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


class AiAssessment(Base):
    __tablename__ = "ai_assessments"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    machine_id = Column(
        Integer,
        ForeignKey("machines.id"),
        nullable=False
    )

    assessment_time = Column(
        DateTime,
        nullable=False
    )

    machine_condition_index = Column(
        Float,
        nullable=False
    )

    remaining_useful_life_hours = Column(
        Float,
        nullable=False
    )

    failure_probability_percent = Column(
        Float,
        nullable=False
    )
    rpm_reduction = Column(        Float,        nullable=False,        default=0    )

    emergency_shutdown = Column(
        Boolean,
        nullable=False
    )

    accumulation_risk_percent = Column(
        Float,
        nullable=False
    )

    predicted_accumulation_time_hours = Column(
        Float,
        nullable=False
    )

    accumulation_status = Column(
        String(50),
        nullable=False
    )

    machine_health_alert_severity = Column(
        String(50)
    )

    machine_health_alert_message = Column(
        Text
    )

    accumulation_alert_severity = Column(
        String(50)
    )

    accumulation_alert_message = Column(
        Text
    )

    machine_health_recommendation_priority = Column(
        String(50)
    )

    machine_health_recommendation = Column(
        Text
    )

    accumulation_recommendation_priority = Column(
        String(50)
    )

    accumulation_recommendation = Column(
        Text
    )

    confidence_percent = Column(
        Float,
        nullable=False
    )

    executive_summary = Column(
        Text
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


class AiRootCause(Base):
    __tablename__ = "ai_root_causes"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    assessment_id = Column(
        BigInteger,
        ForeignKey(
            "ai_assessments.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    parameter_name = Column(
        String(100),
        nullable=False
    )

    impact_percent = Column(
        Float,
        nullable=False
    )


# app/schemas/telemetry.py

