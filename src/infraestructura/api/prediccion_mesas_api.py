from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query

from src.application.use_cases.predicciones.entrenar_prediccion_mesas import EntrenarPrediccionMesasUseCase
from src.application.use_cases.predicciones.predecir_tiempo_ocupacion import PredecirTiempoOcupacionUseCase
from src.infraestructura.adapters.prediccion_mesas_adapter import PrediccionMesasAdapter
from src.infraestructura.repositories.prediccion_mesas_repository import PrediccionMesasRepositoryImpl

router = APIRouter()


@router.get(
    "/entrenar",
    summary="Entrenar modelo de ocupación de mesas",
    description="Lee la tabla ventas, entrena el modelo y lo guarda en Supabase Storage por local.",
)
async def entrenar_modelo_mesas(local: str | None = Query(None, description="Local para entrenar el modelo")) -> dict[str, Any]:
    try:
        repository = PrediccionMesasRepositoryImpl(PrediccionMesasAdapter())
        return EntrenarPrediccionMesasUseCase(repository).ejecutar(local=local)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - guard against unexpected failures
        raise HTTPException(status_code=500, detail=f"Error inesperado al entrenar el modelo: {exc}") from exc


@router.get(
    "/predecir",
    summary="Predecir tiempo de ocupación de mesas",
    description="Recibe la cantidad de personas y el local para estimar el tiempo de ocupación.",
)
async def predecir_mesas(
    cantidad_personas: int = Query(..., ge=0, description="Cantidad de personas en la mesa"),
    local: str | None = Query(None, description="Local para el que se estima el tiempo"),
    es_dia_festivo: bool = Query(False, description="Indica si el día es festivo"),
) -> dict[str, Any]:
    try:
        repository = PrediccionMesasRepositoryImpl(PrediccionMesasAdapter())
        return PredecirTiempoOcupacionUseCase(repository).ejecutar(
            cantidad_personas,
            local=local,
            es_dia_festivo=es_dia_festivo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - guard against unexpected failures
        raise HTTPException(status_code=500, detail=f"Error inesperado al predecir: {exc}") from exc
