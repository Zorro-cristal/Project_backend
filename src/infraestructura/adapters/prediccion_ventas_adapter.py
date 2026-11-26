import io
from pathlib import Path
from typing import Any, Dict

import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error

from src.configs.settings import get_settings
from src.infraestructura.config.supabase import get_supabase_client


class PrediccionVentasAdapter:
    def __init__(self, path: str | Path | None = None):
        self.model = self._load_model(path)

    @staticmethod
    def guardar_modelo_local(payload: Dict[str, Any], path: str | Path) -> Path:
        model_path = Path(path)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(payload, model_path)
        return model_path

    @staticmethod
    def serializar_payload(payload: Dict[str, Any]) -> bytes:
        buffer = io.BytesIO()
        joblib.dump(payload, buffer)
        return buffer.getvalue()

    @staticmethod
    def guardar_modelo_remoto(payload: Dict[str, Any]) -> None:
        settings = get_settings()
        supabase = get_supabase_client()
        storage = supabase.storage.from_(settings.SUPABASE_STORAGE_BUCKET_VENTAS_MODELS)
        data = PrediccionVentasAdapter.serializar_payload(payload)
        object_path = settings.SUPABASE_STORAGE_OBJECT_VENTAS_MODEL

        try:
            storage.upload(
                path=object_path,
                file=data,
                file_options={"content-type": "application/octet-stream"},
            )
        except Exception as exc:
            message = str(exc)
            if "409" not in message and "Duplicate" not in message and "already exists" not in message:
                raise
            try:
                storage.remove(object_path)
            except Exception:
                pass
            storage.upload(
                path=object_path,
                file=data,
                file_options={"content-type": "application/octet-stream"},
            )

    def _load_model(self, path: str | Path | None = None) -> Dict[str, Any]:
        try:
            settings = get_settings()
            supabase = get_supabase_client()
            storage = supabase.storage.from_(settings.SUPABASE_STORAGE_BUCKET_VENTAS_MODELS)
            obj = storage.download(settings.SUPABASE_STORAGE_OBJECT_VENTAS_MODEL)
            data = self._to_bytes(obj)
            payload = joblib.load(io.BytesIO(data))
            if not isinstance(payload, dict) or "model" not in payload:
                raise ValueError("El payload del modelo no tiene el formato esperado.")
            return payload
        except Exception as storage_error:
            model_path = Path(path) if path else (
                Path(__file__).resolve().parents[2] / "ml" / "ventas_prediccion" / "ventas_model.joblib"
            )
            if not model_path.exists():
                raise FileNotFoundError(
                    f"No existe un modelo entrenado en Supabase ni en {model_path}."
                ) from storage_error
            payload = joblib.load(model_path)
            if not isinstance(payload, dict) or "model" not in payload:
                raise ValueError("El archivo del modelo no tiene el formato esperado.")
            return payload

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
        except Exception as exc:
            raise ValueError("No se pudo convertir la descarga a bytes.") from exc

    def obtenerPrediccionVentas(self, datos_entrada: Dict[str, Any]) -> list[float]:
        records = datos_entrada.get("features", [])
        if not records:
            return []

        features = pd.DataFrame(records)
        feature_columns = self.model.get("feature_columns")
        if feature_columns:
            features = features.reindex(columns=feature_columns, fill_value=0)

        predictions = self.model["model"].predict(features)
        return [float(value) for value in predictions]

    @staticmethod
    def calcular_error_absoluto_medio(
        model: Any,
        features: pd.DataFrame,
        targets: pd.Series,
    ) -> float:
        predictions = model.predict(features)
        return float(mean_absolute_error(targets, predictions))
        predictions = model.predict(features)
        return float(mean_absolute_error(targets, predictions))

