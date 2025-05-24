"""Script principal del Sistema Integral de Gestión de Crédito.

Integra todos los módulos del sistema y ejecuta el flujo completo.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from modulos.postulacion.postulacion_cliente import PostulacionCliente
try:
    try:
        from solicitud_credito.generador_solicitudes import GeneradorSolicitudes
    except ImportError:
        from solicitud_credito.generador_solicitudes import GeneradorSolicitudes
except ImportError:
    # Fallback import path if module structure is different
    from solicitud_credito.generador_solicitudes import GeneradorSolicitudes
from modulos.aprobacion.evaluacion_credito import EvaluacionCredito

def configurar_logging():
    """Configura el sistema de logging."""
    # Crear directorio de logs si no existe
    Path('logs').mkdir(exist_ok=True)
    
    # Configurar formato y handlers
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    handlers = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(
            f'logs/sistema_credito_{datetime.now().strftime("%Y%m%d")}.log'
        )
    ]
    
    # Aplicar configuración
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=handlers
    )

def ejecutar_flujo_completo(num_solicitudes: int = 5) -> List[Dict]:
    """Ejecuta el flujo completo del sistema de crédito.
    
    Args:
        num_solicitudes: Número de solicitudes a procesar
        
    Returns:
        List[Dict]: Resultados del procesamiento
    """
    logger = logging.getLogger(__name__)
    resultados = []
    
    try:
        logger.info(f'Iniciando procesamiento de {num_solicitudes} solicitudes')
        
        # Inicializar componentes
        postulacion = PostulacionCliente()
        generador = GeneradorSolicitudes()
        evaluador = EvaluacionCredito()
        
        # Procesar solicitudes
        for i in range(num_solicitudes):
            logger.info(f'Procesando solicitud {i+1}/{num_solicitudes}')
            
            # Generar solicitud
            solicitud = generador.generar_solicitud()
            
            # Evaluar solicitud
            evaluacion = evaluador.evaluar_solicitud(solicitud)
            
            # Guardar resultado
            resultado = {
                'solicitud_id': solicitud.id_solicitud,
                'evaluacion_id': evaluacion.id_evaluacion,
                'monto_solicitado': solicitud.monto_solicitado,
                'monto_aprobado': evaluacion.monto_aprobado,
                'aprobado': evaluacion.aprobado,
                'puntaje': evaluacion.puntaje_total
            }
            resultados.append(resultado)
            
            logger.info(
                f'Solicitud {solicitud.id_solicitud} procesada - '
                f'Aprobada: {evaluacion.aprobado}'
            )
        
        logger.info('Procesamiento completado exitosamente')
        return resultados
        
    except Exception as e:
        logger.error(f'Error en flujo principal: {str(e)}')
        raise

def main():
    """Punto de entrada principal del sistema."""
    try:
        # Configurar logging
        configurar_logging()
        logger = logging.getLogger(__name__)
        logger.info('Iniciando Sistema Integral de Gestión de Crédito')
        
        # Ejecutar flujo completo
        resultados = ejecutar_flujo_completo()
        
        # Imprimir resumen
        print('\n=== Resumen de Procesamiento ===')
        print(f'Total solicitudes procesadas: {len(resultados)}')
        print(f'Solicitudes aprobadas: {sum(1 for r in resultados if r["aprobado"])}')
        print(f'Monto total aprobado: ${sum(r["monto_aprobado"] for r in resultados):,.0f}')
        
        logger.info('Ejecución completada exitosamente')
        
    except Exception as e:
        logger.error(f'Error fatal en sistema: {str(e)}')
        sys.exit(1)

if __name__ == '__main__':
    main()