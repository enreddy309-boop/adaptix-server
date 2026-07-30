from datetime import datetime, timedelta
from app.database import engine, SessionLocal, Base
from app.models import (
    User,
    Machine,
    Parameter,
    Telemetry,
    Action,
    ProductionRecord,
    MaintenanceEvent,
    AccumulationPrediction,
    QueueTrendRecord,
    Alert,
    Recommendation,
    RootCause,
    HistoricalHotspot,
    Insight
)
from app.auth import get_password_hash

def seed_database():
    print("[Seed Script] Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Users
        if db.query(User).count() == 0:
            print("[Seed Script] Inserting default users...")
            admin_user = User(
                name="Erragari Nikhil Reddy",
                username="admin",
                password_hash=get_password_hash("adaptix123"),
                role="TD ILP.Engineer.ILP",
                last_login=datetime.now()
            )
            nikhil_user = User(
                name="Erragari Nikhil Reddy",
                username="nikhil.reddy",
                password_hash=get_password_hash("adaptix123"),
                role="TD ILP.Engineer.ILP",
                last_login=datetime.now()
            )
            db.add_all([admin_user, nikhil_user])

        # 2. Machines
        if db.query(Machine).count() == 0:
            print("[Seed Script] Inserting default machines...")
            machines = [
                Machine(id=1, machine_code="WD001", machine_name="Wire Drawing", health_score=95, accumulation_risk="LOW", status="HEALTHY"),
                Machine(id=2, machine_code="CH002", machine_name="Cold Heading", health_score=82, accumulation_risk="MEDIUM", status="WARNING"),
                Machine(id=3, machine_code="TR003", machine_name="Thread Rolling", health_score=68, accumulation_risk="HIGH", status="CRITICAL")
            ]
            db.add_all(machines)

        # 3. Parameters
        if db.query(Parameter).count() == 0:
            print("[Seed Script] Inserting parameters...")
            params = [
                Parameter(parameter_code="temperature", parameter_name="Temperature"),
                Parameter(parameter_code="vibration", parameter_name="Vibration"),
                Parameter(parameter_code="rpm", parameter_name="RPM"),
                Parameter(parameter_code="current", parameter_name="Current")
            ]
            db.add_all(params)

        # 4. Telemetry Records (past 5 hours for queue trend & maintenance trends)
        if db.query(Telemetry).count() == 0:
            print("[Seed Script] Inserting multi-hour sample telemetry...")
            now = datetime.now()
            telemetries = []
            for h_offset in range(5):
                t_stamp = now - timedelta(hours=4 - h_offset)
                # Node 1: WD001
                telemetries.append(Telemetry(timestamp=t_stamp, machine_id="WD001", temperature=72.0 + h_offset, vibration=1.2, rpm=1450, current=18.5, production_count=1200, queue_length=20 + h_offset * 2, processing_rate=850.0))
                # Node 2: CH002
                telemetries.append(Telemetry(timestamp=t_stamp, machine_id="CH002", temperature=84.5 + h_offset, vibration=3.8, rpm=1200, current=24.1, production_count=1150, queue_length=40 + h_offset * 4, processing_rate=780.0))
                # Node 3: TR003
                telemetries.append(Telemetry(timestamp=t_stamp, machine_id="TR003", temperature=92.1 + h_offset, vibration=5.4, rpm=980, current=31.0, production_count=950, queue_length=60 + h_offset * 8, processing_rate=650.0))
            db.add_all(telemetries)

        # 5. Actions (Maintenance & Accumulation Alerts/Recommendations)
        if db.query(Action).count() == 0:
            print("[Seed Script] Inserting action alerts and recommendations...")
            actions = [
                Action(action_type="ALERT", category="maintenance", severity="85%", machine_id=3, title="Thread Rolling Vibration Spike", message="Bearing vibration on Thread Rolling machine exceeded 85% safety threshold.", status="ACTIVE"),
                Action(action_type="RECOMMENDATION", category="maintenance", severity="70%", machine_id=2, title="Cold Heading Belt Inspection", message="Inspect drive belt alignment on Cold Heading machine during shift break.", status="ACTIVE"),
                Action(action_type="ALERT", category="accumulation", severity="92%", machine_id=3, title="Thread Rolling Station Bottleneck", message="Accumulation predicted at Thread Rolling station in 12 minutes due to queue growth.", status="ACTIVE"),
                Action(action_type="RECOMMENDATION", category="accumulation", severity="60%", machine_id=1, title="Reduce Upstream Feed Rate", message="Reduce Wire Drawing feed rate by 8% to balance flow with Thread Rolling.", status="ACTIVE")
            ]
            db.add_all(actions)

        # 6. Production Records (recorded_at over today's hours)
        if db.query(ProductionRecord).count() == 0:
            print("[Seed Script] Inserting production records...")
            now = datetime.now()
            today_start = datetime.combine(now.date(), datetime.min.time())
            p_records = []
            for h in range(now.hour + 1):
                rec_time = today_start + timedelta(hours=h)
                p_records.append(ProductionRecord(recorded_at=rec_time, total=1200 + h * 50, accepted=1150 + h * 45, rejected=50 + h * 5, throughput=850.0 + h * 10))
            db.add_all(p_records)

        # 7. Maintenance Events
        if db.query(MaintenanceEvent).count() == 0:
            print("[Seed Script] Inserting maintenance events...")
            events = [
                MaintenanceEvent(machine_name="Thread Rolling", activity="Bearing Replacement", event_type="UPCOMING", event_date="2026-08-01"),
                MaintenanceEvent(machine_name="Cold Heading", activity="Belt Inspection", event_type="UPCOMING", event_date="2026-08-05"),
                MaintenanceEvent(machine_name="Wire Drawing", activity="Die Cleaning", event_type="UPCOMING", event_date="2026-08-10"),
                MaintenanceEvent(machine_name="Cold Heading", activity="Lubrication", event_type="HISTORY", event_date="2026-07-10"),
                MaintenanceEvent(machine_name="Wire Drawing", activity="Calibration", event_type="HISTORY", event_date="2026-07-05")
            ]
            db.add_all(events)

        # 8. Accumulation Prediction
        if db.query(AccumulationPrediction).count() == 0:
            print("[Seed Script] Inserting accumulation prediction snapshot...")
            pred = AccumulationPrediction(
                next_node="Thread Rolling",
                station_name="Thread Rolling Station",
                risk_level=92,
                predicted_time="12 min",
                confidence=96,
                queue_growth=14,
                potential_loss=120
            )
            db.add(pred)

        # 9. Queue Trend
        if db.query(QueueTrendRecord).count() == 0:
            print("[Seed Script] Inserting queue trend data...")
            trends = [
                QueueTrendRecord(time_label="08:00", node1=20, node2=40, node3=60),
                QueueTrendRecord(time_label="09:00", node1=25, node2=48, node3=72),
                QueueTrendRecord(time_label="10:00", node1=30, node2=55, node3=90)
            ]
            db.add_all(trends)

        # 10. Alerts
        if db.query(Alert).count() == 0:
            print("[Seed Script] Inserting alerts...")
            alerts = [
                Alert(category="DASHBOARD", severity="CRITICAL", message="Accumulation predicted at Thread Rolling", time_label="2 min ago"),
                Alert(category="ACCUMULATION", severity="CRITICAL", message="Accumulation predicted in 12 minutes.", time_label="2 min ago"),
                Alert(category="INSIGHTS", severity="critical", title="Accumulation Predicted", message="Thread Rolling queue expected to overflow in 12 minutes.", time_label="2 min ago")
            ]
            db.add_all(alerts)

        # 11. Recommendations
        if db.query(Recommendation).count() == 0:
            print("[Seed Script] Inserting recommendations...")
            recs = [
                Recommendation(category="ACCUMULATION", priority="HIGH", title="Reduce Feed Rate", description="Reduce upstream feed rate by 8%", message="Reduce upstream feed rate by 8%"),
                Recommendation(category="INSIGHTS", priority="HIGH", title="Reduce Feed Rate", description="Reduce upstream feed rate by 8% to prevent queue build-up.", message="Reduce upstream feed rate by 8%")
            ]
            db.add_all(recs)

        # 12. Root Cause Factors
        if db.query(RootCause).count() == 0:
            print("[Seed Script] Inserting root cause factors...")
            roots = [
                RootCause(machine="Thread Rolling", parameter="Speed", impact=42),
                RootCause(machine="Thread Rolling", parameter="Vibration", impact=28),
                RootCause(machine="Cold Heading", parameter="Temperature", impact=15)
            ]
            db.add_all(roots)

        # 13. Historical Hotspots
        if db.query(HistoricalHotspot).count() == 0:
            print("[Seed Script] Inserting historical hotspots...")
            hotspots = [
                HistoricalHotspot(machine="Thread Rolling", events=18),
                HistoricalHotspot(machine="Cold Heading", events=12),
                HistoricalHotspot(machine="Wire Drawing", events=3)
            ]
            db.add_all(hotspots)

        # 14. Top Insights
        if db.query(Insight).count() == 0:
            print("[Seed Script] Inserting insights...")
            insights = [
                Insight(category="DASHBOARD", message="Thread Rolling speed variation contributes 42% of accumulation risk."),
                Insight(category="ACCUMULATION", message="Thread Rolling speed fluctuations contribute 42% of accumulation risk.")
            ]
            db.add_all(insights)

        db.commit()
        print("[Seed Script] Data seeding successfully completed!")
    except Exception as e:
        db.rollback()
        print(f"[Seed Script Error] {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()