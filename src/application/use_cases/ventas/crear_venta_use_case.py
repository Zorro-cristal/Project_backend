from datetime import datetime
from typing import Any, Dict, List

from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import VentaRepository
from src.domain.services.reference_validation_service import \
    validar_fk_existente
from src.infraestructura.services.cuota_venta_service import \
    crear_cuotas_para_venta
from src.infraestructura.services.detalle_venta_service import (
    actualizar_detalle_venta, crear_detalle_venta)
from src.infraestructura.services.pago_venta_service import \
    registrar_pago_contado
from src.infraestructura.services.timbrado_service import \
    emitir_cod_num_venta_srv


class CrearVentaUseCase:
    def __init__(self, venta_repository: VentaRepository):
        self.venta_repository = venta_repository

    async def ejecutar(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # 1. Validaciones de Negocio (Pre-condiciones)
        id_cliente = payload.get('id_clientefk')
        id_local = payload.get('id_localfk')

        if id_cliente is None or id_local is None:
            raise ValueError("El ID del cliente y del local son obligatorios.")

        # Validar existencia de dependencias usando el repositorio (Contrato)
        await validar_fk_existente(
            id_cliente,
            self.venta_repository.obtener_por_filtros(filtros={'id': id_cliente}), # Nota: El repo debe soportar obtener por ID o filtros
            'id',
            f"Cliente con ID {id_cliente} no existe",
        )
        # (Nota: Para simplificar este primer paso, asumimos que las validaciones de FK 
        # se pueden realizar mediante el repositorio ya definido).

        # 2. Lógica de Negocio / Orquestación
        # Aquí es donde extraemos la lógica del antiguo venta_service.py
        # Por ahora, preparamos los datos básicos para la entidad de dominio.
        
        detalles_procesados = []
        if payload.get("detalles_venta"):
            for d in payload["detalles_venta"]:
                precio_raw = d.get("precio", 0)
                # Si el precio es una lista, usamos el 'monto' del primer elemento
                if isinstance(precio_raw, list) and len(precio_raw) > 0:
                    precio_final = float(precio_raw[0].get("monto", 0))
                else:
                    precio_final = float(precio_raw) if precio_raw is not None else 0.0
                
                d["precio"] = precio_final
                detalles_procesados.append(d)

        venta = Venta(
            id=None,
            fecha="N/A", # Se generará en el repositorio o mediante un servicio de tiempo
            total_cuotas=payload.get('total_cuotas', 0),
            monto_entrega=float(payload.get('monto_entrega', 0)),
            tipo_credito=payload.get('tipo_credito', 0),
            estado=payload.get('estado', 1),
            cod_num=payload.get('cod_num'),
            clima=payload.get('clima'),
            temperatura=payload.get('temperatura'),
            humedad=payload.get('humedad'),
            velocidad_viento=float(payload.get('velocidad_viento', 0)),
            lluvia=float(payload.get('lluvia', 0)),
            precipitaciones=float(payload.get('precipitaciones', 0)),
            evento_festivo=bool(payload.get('evento_festivo')),
            cantidad_personas=payload.get('cantidad_personas'),
            ocupacion=None,
            id_cliente=id_cliente,
            id_cobrador=payload.get('id_cobradorfk'),
            id_secuencias_venta=payload.get('id_secuencias_ventafk'),
            actualizado_por=payload.get('actualizado_por')
        )

        # 3. Persistencia (Efecto Secundario)
        # El repositorio se encarga de la inserción y generación de IDs/Códigos
        resultado = await self.venta_repository.guardar(venta)
        
        return resultado
