from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base

from app.api import (
    auth_routes,
    dashboard_routes,
    production_routes,
    maintenance_routes,
    accumulation_routes,
    insights_routes
)

from app.mqtt.consumer import (
    start_mqtt_consumer,
    stop_mqtt_consumer
)



Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Starting MQTT Consumer")

    start_mqtt_consumer()

    yield

    print("Stopping MQTT Consumer")

    stop_mqtt_consumer()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Production-ready FastAPI backend for ADAPTIX smart manufacturing suite.",
    lifespan=lifespan
)



origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://adaptix-ui.s3-website-us-east-1.amazonaws.com",
]

origins = ["*"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(production_routes.router)
app.include_router(maintenance_routes.router)
app.include_router(accumulation_routes.router)
app.include_router(insights_routes.router)


@app.get("/", tags=["Health"])
def health_check():

    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)