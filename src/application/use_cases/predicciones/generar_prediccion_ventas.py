from typing import Any, Dict

import pandas as pd

from src.domain.repositories.prediccion_ventas_repository import \
    PrediccionVentasRepository


class GenerarPrediccionVentasUseCase:
    def __init__(self, repository: PrediccionVentasRepository):
        self.repository = repository

    async def ejecutar(self, datos_entrada: Dict[str, Any]) -> list[float]:
        # 1. Obtener historial
        historial = self.repository.obtenerHistorialVentas()
        
        if historial.empty:
            raise ValueError("No hay datos de historial para construir features.")

        # 2. Ingeniería de características (Lógica de Dominio/Aplicación)
        features = self._build_feature_frame(historial)
        
        # 3. Entrenamiento y persistencia (Simulado por ahora, el repositorio manejará la carga/guardado)
        # En una implementación real, aquí llamaríamos a un servicio de ML o al adaptador directamente
        # para obtener las predicciones basadas en el modelo cargado.
        
        # Por ahora, devolvemos una respuesta vacía o simulada hasta que se integre el motor de inferencia
        return []

    def _build_feature_frame(self, historial: pd.DataFrame) -> pd.DataFrame:
        data = historial.copy()
        if "fecha" not in data.columns:
            raise ValueError("El DataFrame debe incluir la columna 'fecha'.")

        data["fecha"] = pd.to_datetime(data["fecha"], utc=True)
        data["fecha"] = data["fecha"].dt.tz_convert(None)
        data = data.sort_values("fecha").reset_index(drop=True)

        if "evento_festivo" not in data.columns:
            data["evento_festivo"] = False
        
        if "condicion_clima" not in data.columns:
            data["condicion_clima"] = "desconocido"

        features = pd.DataFrame({
            "dia_semana": data["fecha"].dt.dayofweek,
            "mes": data["fecha"].dt.month,
            "fin_de_semana": data["fecha"].dt.dayofweek.isin([5, 6]).astype(bool),
            "fin_de_mes": data["fecha"].apply(lambda x: (x + pd.Timedelta(days=1)).month != x.month).astype(bool),
            "evento_festivo": data["evento_festivo"].fillna(False).astype(bool),
            "cercania_pago": data["fecha"].apply(lambda x: x.day >= 25 or x.day <= 5).astype(bool),
        })

        # Normalización de clima (Lógica que estaba en el adaptador)
        def _normalize_clima_value(value: Any) -> str:
            if value is None or pd.isna(value):
                return "desconocido"
            normalized = str(value).strip().lower()
            normalized = "_".join(normalized.split())
            return normalized or "desconocido"

        data["condicion_clima"] = data["condicion_clima"].apply(_normalize_clima_value)
        clima_dummies = pd.get_dummies(data["condicion_clima"], prefix="clima", dtype=int)
        features = pd.concat([features, clima_dummies], axis=1)

        for column in ["temperatura", "humedad", "velocidad_viento", "lluvia", "precipitaciones"]:
            if column in data.columns:
                features[column] = pd.to_numeric(data[column], errors="coerce").fillna(0)

        return features