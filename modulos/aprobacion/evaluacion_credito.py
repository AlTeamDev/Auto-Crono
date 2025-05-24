"""Módulo para la evaluación y aprobación de solicitudes de crédito.

Implementa el sistema de puntuación y decisión de aprobación de créditos.
"""

import logging
from datetime import datetime
from typing import Dict, Optional, Tuple
from pydantic import BaseModel
# Corrected import for the Pydantic model SolicitudCredito
from ..solicitud_credito.generador_solicitudes import SolicitudCredito 

class ResultadoEvaluacion(BaseModel):
    """Modelo para el resultado de evaluación de crédito."""
    id_evaluacion: str
    id_solicitud: str
    puntaje_total: float
    aprobado: bool
    motivo_rechazo: Optional[str]
    fecha_evaluacion: datetime
    monto_aprobado: float
    plazo_aprobado: int

class EvaluacionCredito:
    """Clase principal para evaluación de solicitudes de crédito."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        
        # Configuración de puntajes
        self.pesos_evaluacion = {
            'perfil_cliente': 0.4,
            'capacidad_pago': 0.3,
            'historial_crediticio': 0.2,
            'estabilidad_laboral': 0.1
        }
    
    def evaluar_solicitud(self, solicitud: SolicitudCredito) -> ResultadoEvaluacion:
        """Evalúa una solicitud de crédito y determina su aprobación.
        
        Args:
            solicitud: Solicitud de crédito a evaluar
            
        Returns:
            ResultadoEvaluacion: Resultado detallado de la evaluación
        """
        try:
            self.logger.info(f'Iniciando evaluación de solicitud: {solicitud.id_solicitud}')
            
            # Calcular puntajes por criterio
            puntaje_perfil = self._evaluar_perfil_cliente(solicitud)
            puntaje_capacidad = self._evaluar_capacidad_pago(solicitud)
            puntaje_historial = self._evaluar_historial_crediticio(solicitud)
            puntaje_laboral = self._evaluar_estabilidad_laboral(solicitud)
            
            # Calcular puntaje total ponderado
            puntaje_total = (
                puntaje_perfil * self.pesos_evaluacion['perfil_cliente'] +
                puntaje_capacidad * self.pesos_evaluacion['capacidad_pago'] +
                puntaje_historial * self.pesos_evaluacion['historial_crediticio'] +
                puntaje_laboral * self.pesos_evaluacion['estabilidad_laboral']
            )
            
            # Determinar aprobación y ajustes
            aprobado, motivo, monto_ajustado, plazo_ajustado = \
                self._determinar_aprobacion(puntaje_total, solicitud)
            
            # Generar resultado
            resultado = ResultadoEvaluacion(
                id_evaluacion=self._generar_id_evaluacion(),
                id_solicitud=solicitud.id_solicitud,
                puntaje_total=round(puntaje_total, 2),
                aprobado=aprobado,
                motivo_rechazo=motivo,
                fecha_evaluacion=datetime.now(),
                monto_aprobado=monto_ajustado,
                plazo_aprobado=plazo_ajustado
            )
            
            self.logger.info(
                f'Evaluación completada: {resultado.id_evaluacion} - '
                f'Aprobado: {resultado.aprobado}'
            )
            return resultado
            
        except Exception as e:
            self.logger.error(f'Error en evaluación de crédito: {str(e)}')
            raise
    
    def _evaluar_perfil_cliente(self, solicitud: SolicitudCredito) -> float:
        """Evalúa el perfil del cliente."""
        score = 0.5
        
        if solicitud.producto.get('nombre') == "Crédito Emergencia":
            score += 0.1
            
        if solicitud.motivo.get('nombre') in ["Gastos Médicos", "Estudios"]:
            score += 0.1
            
        if solicitud.monto_solicitado < 1000000:
            score += 0.1
        elif solicitud.monto_solicitado > 10000000:
            score -= 0.1
            
        return max(0.0, min(1.0, score))
    
    def _evaluar_capacidad_pago(self, solicitud: SolicitudCredito) -> float:
        """Evalúa la capacidad de pago."""
        score = 0.5
        
        if solicitud.plazo_meses == 0: # Avoid division by zero
            return 0.0

        ratio = solicitud.monto_solicitado / solicitud.plazo_meses
        
        if ratio < 50000:
            score += 0.2
        elif ratio < 150000:
            score += 0.1
        elif ratio > 250000:
            score -= 0.1
            
        return max(0.0, min(1.0, score))
    
    def _evaluar_historial_crediticio(self, solicitud: SolicitudCredito) -> float:
        """Evalúa el historial crediticio."""
        return 0.75
    
    def _evaluar_estabilidad_laboral(self, solicitud: SolicitudCredito) -> float:
        """Evalúa la estabilidad laboral."""
        return 0.7
    
    def _determinar_aprobacion(
        self, 
        puntaje: float, 
        solicitud: SolicitudCredito
    ) -> Tuple[bool, Optional[str], float, int]:
        """Determina la aprobación y ajustes necesarios."""
        if puntaje >= 0.8:
            return True, None, solicitud.monto_solicitado, solicitud.plazo_meses
        elif puntaje >= 0.6:
            monto_ajustado = solicitud.monto_solicitado * 0.8
            return True, None, monto_ajustado, solicitud.plazo_meses
        else:
            return False, 'Puntaje insuficiente', 0, 0
    
    def _generar_id_evaluacion(self) -> str:
        """Genera un ID único para la evaluación."""
        return f'EVAL-{datetime.now().strftime("%Y%m%d")}-{hash(datetime.now())%10000:04d}'