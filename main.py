import os
from pathlib import Path

import joblib
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(
    title="AquaCheck API",
    description="Water potability prediction API powered by scikit-learn models.",
    version="1.0.0",
)

allowed_origins = os.environ.get("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
FRONTEND_DIR = BASE_DIR / "frontend"

models = {
    "random_forest": joblib.load(MODELS_DIR / "random_forest.pkl"),
    "decision_tree": joblib.load(MODELS_DIR / "decision_tree.pkl"),
    "logistic_regression": joblib.load(MODELS_DIR / "logistic_regression.pkl"),
}


class WaterSample(BaseModel):
    ph: float = Field(ge=0, le=14)
    Hardness: float = Field(ge=0)
    Solids: float = Field(ge=0)
    Chloramines: float = Field(ge=0)
    Sulfate: float = Field(ge=0)
    Conductivity: float = Field(ge=0)
    Organic_carbon: float = Field(ge=0)
    Trihalomethanes: float = Field(ge=0)
    Turbidity: float = Field(ge=0)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "models": list(models.keys()),
    }


@app.post("/predict")
def predict_water(
    sample: WaterSample,
    model_name: str = "random_forest",
):
    model = models.get(model_name)
    if model is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid model selected",
        )

    data = pd.DataFrame([sample.model_dump()])
    prediction = int(model.predict(data)[0])

    return {
        "prediction": prediction,
        "result": "Potable" if prediction == 1 else "Non-Potable",
        "model": model_name,
    }


app.mount(
    "/",
    StaticFiles(
        directory=FRONTEND_DIR,
        html=True,
    ),
    name="frontend",
)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
