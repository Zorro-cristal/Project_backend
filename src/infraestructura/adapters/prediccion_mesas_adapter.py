from datetime import datetime, timezone
import io
from pathlib import Path
from typing import Any, Dict

import joblib
import pandas as pd

from src.configs.settings import get_settings
from src.infraestructura.config.supabase import get_supabase_client


class PrediccionMesasAdapter:
    def __init__(self):
        self.model: Dict[str, Any] | None = None

    @staticmethod
    def serializar_payload(payload: Dict[str, Any]) -> bytes:
        buffer = io.BytesIO()
        joblib.dump(payload, buffer)
        return buffer.getvalue()

    def cargar_modelo_en_memoria(self) -> Dict[str, Any] | None:
        if self.model is not None:
            return self.model

        try:
            settings = get_settings()
            supabase = get_supabase_client()
            storage = supabase.storage.from_(settings.SUPABASE_STORAGE_BUCKET_MESAS_MODELS)
            obj = storage.download(settings.SUPABASE_STORAGE_OBJECT_MESAS_MODEL)
            payload = joblib.load(io.BytesIO(self._to_bytes(obj)))
            if not isinstance(payload, dict):
                raise ValueError("Payload de modelo inválido.")
            self.model = self._normalizar_payload_modelo(payload)
            return self.model
        except Exception:
            model_path = Path(__file__).resolve().parents[2] / "ml" / "mesas_prediccion" / "mesas_model.joblib"
            try:
                if model_path.exists():
                    payload = joblib.load(model_path)
                    self.model = self._normalizar_payload_modelo(payload)
            except Exception:
                self.model = None
            return self.model

    @staticmethod
    def _to_bytes(obj: Any) -> bytes:
        if isinstance(obj, (bytes, bytearray)):
            return bytes(obj)
        if hasattr(obj, "read"):
            return obj.read()
        for attribute in ("content", "data"):
            value = getattr(obj, attribute, None)
            if isinstance(value, (bytes, bytearray)):
                return bytes(value)
        try:
            return bytes(obj)
        except Exception:
            return b""

    def _normalizar_payload_modelo(self, payload: Any) -> Dict[str, Any]:
        if isinstance(payload, dict) and "model_by_local" in payload:
            return payload

        from sklearn.linear_model import LinearRegression
        if isinstance(payload, LinearRegression):
            return {
                "model_by_local": {"general": payload},
                "feature_columns": ["cantidad_personas", "es_fin_de_semana"],
                "created_at": datetime.now(timezone.utc).isoformat(),
            }

        raise ValueError("El archivo del modelo no tiene el formato esperado.")

    def obtenerPrediccionMesas(self, datos_entrada: Dict[str, Any]) -> int | None:
        payload = (
            datos_entrada["payload"]
            if "payload" in datos_entrada
            else self.cargar_modelo_en_memoria()
        )
        if payload is None:
            return None

        local_key = str(datos_entrada["local_key"])
        model_by_local = payload.get("model_by_local", {})
        model = model_by_local.get(local_key) or model_by_local.get("general")
        if model is None:
            return None

        features = [[
            float(datos_entrada["cantidad_personas"]),
            1.0 if datos_entrada["es_fin_de_semana"] else 0.0,
        ]]
        return int(round(float(model.predict(features)[0])))
