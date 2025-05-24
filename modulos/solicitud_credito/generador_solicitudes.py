"""Módulo para la generación y gestión de solicitudes de crédito.

Maneja la creación aleatoria de solicitudes con diferentes perfiles de riesgo.
"""

import random
import json
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel
from pathlib import Path
import logging

class SolicitudCredito(BaseModel):
    """Modelo de datos para solicitudes de crédito."""
    id_solicitud: str
    rut_cliente: str
    producto: Dict[str, str]
    motivo: Dict[str, str]
    monto_solicitado: float
    plazo_meses: int
    forma_pago: Dict[str, str]
    fecha_solicitud: datetime

class GeneradorSolicitudes:
    """Clase para generar solicitudes de crédito aleatorias."""
    
    def __init__(self, config_path: str = 'config/config_credito.json'):
        self.logger = logging.getLogger(__name__)
        self.config = self._cargar_configuracion(config_path)
        
    def _cargar_configuracion(self, config_path: str) -> dict:
        """Carga la configuración desde archivo JSON."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f'Error cargando configuración: {str(e)}')
            raise
    
    def generar_solicitud(self, perfil_riesgo: str = 'medio') -> SolicitudCredito:
        """Genera una solicitud de crédito aleatoria según perfil de riesgo.
        
        Args:
            perfil_riesgo: Nivel de riesgo ('bajo', 'medio', 'alto')
            
        Returns:
            SolicitudCredito: Nueva solicitud generada
        """
        try:
            # Generar datos según perfil
            producto = random.choice(self.config['productos'])
            motivo = random.choice(self.config['motivos_credito'])
            forma_pago = random.choice(self.config['formas_pago'])
            
            # Ajustar monto según perfil de riesgo
            monto_base = self._calcular_monto_base(perfil_riesgo)
            monto_final = self._ajustar_monto_riesgo(monto_base, perfil_riesgo)
            
            solicitud = SolicitudCredito(
                id_solicitud=self._generar_id_solicitud(),
                rut_cliente=self._generar_rut_aleatorio(),
                producto=producto,
                motivo=motivo,
                monto_solicitado=monto_final,
                plazo_meses=random.choice([12, 24, 36, 48, 60]),
                forma_pago=forma_pago,
                fecha_solicitud=datetime.now()
            )
            
            self.logger.info(f'Solicitud generada: {solicitud.id_solicitud}')
            return solicitud
            
        except Exception as e:
            self.logger.error(f'Error generando solicitud: {str(e)}')
            raise
    
    def _calcular_monto_base(self, perfil_riesgo: str) -> float:
        """Calcula el monto base según perfil de riesgo."""
        montos_base = {
            'bajo': 1000000,
            'medio': 5000000,
            'alto': 15000000
        }
        return montos_base.get(perfil_riesgo, 5000000)
    
    def _ajustar_monto_riesgo(self, monto_base: float, perfil_riesgo: str) -> float:
        """Ajusta el monto según el perfil de riesgo."""
        factores_ajuste = {
            'bajo': (0.8, 1.2),
            'medio': (0.6, 1.4),
            'alto': (0.4, 1.6)
        }
        factor_min, factor_max = factores_ajuste.get(perfil_riesgo, (0.6, 1.4))
        return round(monto_base * random.uniform(factor_min, factor_max), -4)
    
    def _generar_id_solicitud(self) -> str:
        """Genera un ID único para la solicitud."""
        return f'SOL-{datetime.now().strftime("%Y%m%d")}-{random.randint(1000, 9999)}'
    
    def _generar_rut_aleatorio(self) -> str:
        """Genera un RUT chileno aleatorio válido."""
        numero = random.randint(5000000, 25000000)
        return f'{numero}-{self._calcular_digito_verificador(numero)}'
    
    def _calcular_digito_verificador(self, numero: int) -> str:
        """Calcula el dígito verificador de un RUT."""
        suma = 0
        multiplicador = 2
        while numero > 0:
            suma += (numero % 10) * multiplicador
            multiplicador = multiplicador + 1 if multiplicador < 7 else 2
            numero = numero // 10
        digito = 11 - (suma % 11)
        return 'K' if digito == 10 else '0' if digito == 11 else str(digito)