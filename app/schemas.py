from pydantic import BaseModel, Field
from typing import List, Optional

# --- Auth Schemas ---
class LoginRequest(BaseModel):
    username: str
    password: str

class AuthUser(BaseModel):
    id: int
    name: str
    username: str
    role: str
    lastLogin: str

    class Config:
        populate_by_name = True

class LoginResponse(BaseModel):
    user: AuthUser

# --- Dashboard Schemas ---
class DashboardOverview(BaseModel):
    runningMachines: int
    currentThroughput: int
    activeAlerts: int
    accumulationRisk: str
    overallHealth: int
    productionStatus: str
    accumulationStatus: str
    rpm_reduction: float
    machine_id: int

class MachineOverview(BaseModel):
    id: int
    machine: str
    healthScore: int
    accumulationRisk: str
    status: str

class ProductionSummary(BaseModel):
    total: int
    accepted: int
    rejected: int

class AccumulationSummary(BaseModel):
    nextNode: str
    risk: int
    predictedIn: str

class DashboardAlert(BaseModel):
    severity: str
    message: str

class DashboardInsight(BaseModel):
    message: str

# --- Production Schemas ---
class ProductionDataDTO(BaseModel):
    time: str
    total: int
    accepted: int
    rejected: int
    throughput: int

# --- Maintenance Schemas ---
class DashboardKpis(BaseModel):
    overallHealth: int
    healthyMachines: int
    totalMachines: int
    atRisk: int
    upcomingMaintenance: int

class MachineDTO(BaseModel):
    machineCode: str
    machineName: str

class ParameterDTO(BaseModel):
    parameterCode: str
    parameterName: str

class MachineSummaryDTO(BaseModel):
    machineName: str
    healthScore: int
    status: str

class TrendDataDTO(BaseModel):
    time: str
    value: float

class UpcomingMaintenanceDTO(BaseModel):
    id: int
    machine: str
    activity: str
    dueDate: str

class MaintenanceHistoryDTO(BaseModel):
    id: int
    machine: str
    activity: str
    date: str

# --- Accumulation Schemas ---
class AccumulationOverviewDTO(BaseModel):
    nextNode: str
    stationName: str
    riskLevel: int
    predictedTime: str
    confidence: int
    queueGrowth: int
    potentialLoss: int

class QueueTrendDTO(BaseModel):
    time: str
    node1: int
    node2: int
    node3: int

class RiskRankingDTO(BaseModel):
    node: str
    risk: int
    predictedIn: str

class LineStatusDTO(BaseModel):
    name: str
    status: str

class AccumulationAlertDTO(BaseModel):
    severity: str
    message: str

class AccumulationRecommendationDTO(BaseModel):
    message: str

class RootCauseDTO(BaseModel):
    machine: str
    parameter: str
    impact: int

class HistoricalHotspotDTO(BaseModel):
    machine: str
    events: int

class TopInsightDTO(BaseModel):
    message: str

# --- Insights Schemas ---
class InsightAlertDTO(BaseModel):
    severity: str
    title: str
    message: str
    time: str

class InsightRecommendationDTO(BaseModel):
    title: str
    description: str

# --- Action Schemas ---
class ActionDTO(BaseModel):
    id: int
    actionType: str
    category: str
    severity: str
    machineId: Optional[int] = None
    title: str
    message: str
    status: str
    createdAt: str
    expiresAt: Optional[str] = None


class MachineAssessmentDTO(BaseModel):
    machineName: str
    healthScore: float
    failureProbability: float
    rul: float
    accumulationRisk: float
    confidence: float
    status: str

class InsightSummaryDTO(BaseModel):
    overallHealth: int
    atRiskMachines: int
    averageRul: int
    topRiskMachine: str
    executiveSummary: str
    confidence: float

class TelemetryInput(BaseModel):

    machine_id: int
    machine_name: str

    temperature: float
    vibration: float
    rpm: float
    current: float

    production_count: int
    queue_length: int
    processing_rate: float

    operating_hours: float
    previous_failure: int
    queue_growth: float


# app/schemas/ml.py



class PredictionRequest(BaseModel):

    Stage_Name: str

    Temp_Last: float

    Vibration_Last: float

    Current_Last: float

    RPM_Last: float

    Operating_Hours: float

    Previous_Failure: int

    Production_Last_Minute: float

    Throughput: float

    Queue_Length: float

    Queue_Growth: float
#testing git hub integration