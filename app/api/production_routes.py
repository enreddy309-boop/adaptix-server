from datetime import datetime, date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Telemetry
from app.schemas import ProductionDataDTO

router = APIRouter(tags=["Production"])

def create_zero_record(time_label: str) -> ProductionDataDTO:
    """
    Creates a production record with zero values.
    Used when no database data exists for a specific time bucket.
    """
    return ProductionDataDTO(
        time=time_label,
        total=0,
        accepted=0,
        rejected=0,
        throughput=0,
    )

def get_today_production(
    db: Session,
    now: datetime,
    today: date,
) -> List[ProductionDataDTO]:

    start_datetime = datetime.combine(
        today,
        datetime.min.time()
    )

    records = (
       db.query(
    func.hour(Telemetry.timestamp).label("hour"),
    func.sum(Telemetry.production_count).label("total"),
    func.avg(Telemetry.processing_rate).label("throughput"),
    ).filter(
    Telemetry.timestamp >= start_datetime,
    Telemetry.timestamp <= now,
)
     
        .group_by(
            func.hour(Telemetry.timestamp)
        )
        .order_by(
            func.hour(Telemetry.timestamp)
        )
        .all()
    )

    result = {}

    for hour in range(now.hour + 1):
        result[hour] = create_zero_record(
            f"{hour:02d}:00"
        )

    for record in records:
        hour = int(record.hour)
        total = int(record.total or 0)
        accepted = int(total * 0.97)
        rejected = total - accepted
        result[hour]=ProductionDataDTO(
            time=f"{hour:02d}:00",
            total=total,
            accepted=accepted,
            rejected=rejected,
            throughput=int(record.throughput or 0),
            )
       

    return list(result.values())

def get_yesterday_production(
    db: Session,
    today: date,
) -> List[ProductionDataDTO]:

    yesterday = today - timedelta(days=1)

    start_datetime = datetime.combine(
        yesterday,
        datetime.min.time()
    )

    end_datetime = datetime.combine(
        yesterday,
        datetime.max.time()
    )

    records = (
        db.query(
    func.hour(Telemetry.timestamp).label("hour"),
    func.sum(Telemetry.production_count).label("total"),
    func.avg(Telemetry.processing_rate).label("throughput"),
)
     
        .filter(
            Telemetry.timestamp >= start_datetime,
            Telemetry.timestamp <= end_datetime,
        )
        .group_by(
            func.hour(Telemetry.timestamp)
        )
        .order_by(
            func.hour(Telemetry.timestamp)
        )
        .all()
    )

    result = {}

    for hour in range(24):
        result[hour] = create_zero_record(
            f"{hour:02d}:00"
        )

    for record in records:
        hour = int(record.hour)
        total = int(record.total or 0)
        accepted = int(total * 0.97)
        rejected = total - accepted
        result[hour]=ProductionDataDTO(
            time=f"{hour:02d}:00",
            total=total,
            accepted=accepted,
            rejected=rejected,
            throughput=int(record.throughput or 0),
            )

    return list(result.values())

def get_daily_production(
    db: Session,
    start_date: date,
    end_date: date,
) -> List[ProductionDataDTO]:

    start_datetime = datetime.combine(
        start_date,
        datetime.min.time()
    )

    end_datetime = datetime.combine(
        end_date,
        datetime.max.time()
    )

    records = (
        db.query(
            func.date(
                Telemetry.timestamp
            ).label("production_date"),

            func.sum(
                Telemetry.production_count
            ).label("total"),

            func.sum(
                Telemetry.processing_rate
            ).label("throughput"),
        )
        .filter(
            Telemetry.timestamp >= start_datetime,
            Telemetry.timestamp <= end_datetime,
        )
        .group_by(
            func.date(
                Telemetry.timestamp
            )
        )
        .order_by(
            func.date(
                Telemetry.timestamp
            )
        )
        .all()
    )

    records_by_date = {}

    for record in records:
        record_date = record.production_date

        if isinstance(record_date, str):
            record_date = date.fromisoformat(
                record_date
            )
        total=int(record.total or 0)
        accepted=int(total*0.97)
        rejected=total-accepted

        records_by_date[record_date] = ProductionDataDTO(
            time=str(record_date),
            total=total,
            accepted=accepted,
            rejected=rejected,
            throughput=int(record.throughput or 0),
        )

    result = []
    current_date = start_date

    while current_date <= end_date:
        if current_date in records_by_date:
            result.append(
                records_by_date[current_date]
            )
        else:
            result.append(
                create_zero_record(
                    str(current_date)
                )
            )
        current_date += timedelta(days=1)

    return result

def get_monthly_production(
    db: Session,
    start_date: date,
    end_datetime: datetime,
) -> List[ProductionDataDTO]:

    start_datetime = datetime.combine(
        start_date,
        datetime.min.time()
    )

    records = (
        db.query(
            func.year(
                Telemetry.timestamp
            ).label("year"),

            func.month(
                Telemetry.timestamp
            ).label("month"),

            func.sum(
                Telemetry.production_count
            ).label("total"),


            func.sum(
                Telemetry.processing_rate
            ).label("throughput"),
        )
        .filter(
            Telemetry.timestamp >= start_datetime,
            Telemetry.timestamp <= end_datetime,
        )
        .group_by(
            func.year(
                Telemetry.timestamp
            ),
            func.month(
                Telemetry.timestamp
            ),
        )
        .order_by(
            func.year(
                Telemetry.timestamp
            ),
            func.month(
                Telemetry.timestamp
            ),
        )
        .all()
    )

    records_by_month = {}

    for record in records:
        year = int(record.year)
        month = int(record.month)
        month_key = f"{year}-{month:02d}"
        total=int(record.total or 0),
        accepted=total*(0.97),
        rejected=total-accepted

        records_by_month[month_key] = ProductionDataDTO(
            time=month_key,
            total=total,
            accepted=accepted,
            rejected=rejected,
            throughput=int(record.throughput or 0),
        )

    result = []
    current_year = start_date.year
    current_month = start_date.month

    for _ in range(12):
        month_key = f"{current_year}-{current_month:02d}"

        if month_key in records_by_month:
            result.append(
                records_by_month[month_key]
            )
        else:
            result.append(
                create_zero_record(
                    month_key
                )
            )

        if current_month == 12:
            current_month = 1
            current_year += 1
        else:
            current_month += 1

    return result

@router.get(
    "/production",
    response_model=List[ProductionDataDTO]
)
def get_production(
    range: str = Query("today"),
    startDate: Optional[date] = Query(None),
    endDate: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    now = datetime.now()
    today = now.date()

    if range == "today":
        return get_today_production(db=db, now=now, today=today)
    elif range == "yesterday":
        return get_yesterday_production(db=db, today=today)
    elif range == "week":
        start_date = today - timedelta(days=6)
        return get_daily_production(db=db, start_date=start_date, end_date=today)
    elif range == "month":
        start_date = today - timedelta(days=29)
        return get_daily_production(db=db, start_date=start_date, end_date=today)
    elif range == "year":
        current_month = today.replace(day=1)
        start_year = current_month.year
        start_month = current_month.month - 11
        while start_month <= 0:
            start_month += 12
            start_year -= 1
        start_date = date(start_year, start_month, 1)
        return get_monthly_production(db=db, start_date=start_date, end_datetime=now)
    elif range == "custom":
        if not startDate or not endDate:
            raise HTTPException(status_code=400, detail="startDate and endDate are required for custom range")
        if startDate > endDate:
            raise HTTPException(status_code=400, detail="startDate cannot be greater than endDate")
        return get_daily_production(db=db, start_date=startDate, end_date=endDate)
    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid range. Supported values: today, yesterday, week, month, year, custom"
        )

@router.get(
    "/throughput",
    response_model=List[ProductionDataDTO]
)
def get_throughput(
    range: str = Query("today"),
    startDate: Optional[date] = Query(None),
    endDate: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    return get_production(
        range=range,
        startDate=startDate,
        endDate=endDate,
        db=db,
    )