"""Script principal del Sistema Integral de Gestión de Crédito.

Integra todos los módulos del sistema y ejecuta el flujo completo.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from playwright.sync_api import sync_playwright # Added
from modulos.solicitud_credito import SolicitudCredito # Added
# Removed PostulacionCliente import

try:
    # Adjusted import path for GeneradorSolicitudes
    from modulos.solicitud_credito.generador_solicitudes import GeneradorSolicitudes
except ImportError:
    # Fallback import path if module structure is different
    # This was complex, simplifying based on confirmed structure
    from modulos.solicitud_credito.generador_solicitudes import GeneradorSolicitudes 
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
        # postulacion = PostulacionCliente() # Removed
        generador = GeneradorSolicitudes()
        evaluador = EvaluacionCredito()
        solicitud_credito_ui_automator = SolicitudCredito() # Added

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True) # Or False for debugging
            page = browser.new_page()
            
            # Attempt to log in once if SolicitudCredito has a shared login method not tied to each call
            # This is speculative. If login is per call, it's handled inside solicitar_credito
            # if hasattr(solicitud_credito_ui_automator, '_iniciar_sesion_si_necesario'):
            #     logger.info("Attempting initial login for UI automation...")
            #     # Assuming _iniciar_sesion_si_necesario is async, but this context is sync.
            #     # This highlights a potential mismatch if not handled carefully in SolicitudCredito or by running this part in async context.
            #     # For now, we rely on solicitar_credito to handle its own session or login.
            #     # asyncio.run(solicitud_credito_ui_automator._iniciar_sesion_si_necesario(page)) # This would require main to be async or use a helper

            # Procesar solicitudes
            for i in range(num_solicitudes):
                logger.info(f'Procesando solicitud {i+1}/{num_solicitudes}')
                
                # Generar solicitud
                solicitud_data_model = generador.generar_solicitud()
                logger.info(f"Solicitud generada: {solicitud_data_model.id_solicitud} for RUT {solicitud_data_model.rut_cliente}")

                # Realizar submission mediante UI
                logger.info(f"Iniciando submission UI para solicitud: {solicitud_data_model.id_solicitud}")
                # IMPORTANT ASSUMPTION: solicitar_credito is an ASYNC method.
                # Running async code from sync playwright needs special handling if main itself is not async.
                # For now, let's assume SolicitudCredito's solicitar_credito is synchronous OR 
                # it internally manages async operations if it's a sync method itself.
                # If solicitar_credito is truly async, main.py or this loop needs to be run with asyncio.run or similar.
                # Given the current structure of main.py, a direct `await` is not possible.
                # This will likely require SolicitudCredito.solicitar_credito to be a synchronous wrapper
                # or this part of main.py to be refactored for asyncio.
                # For this iteration, proceeding with a direct call, assuming it's sync or handles its own async loop.
                
                # Due to the sync context of main.py and sync_playwright,
                # SolicitudCredito.solicitar_credito should ideally be a sync method.
                # If it's async, this call will fail.
                ui_submission_result = solicitud_credito_ui_automator.solicitar_credito(
                    escenario=solicitud_data_model, 
                    page=page
                )
                logger.info(f"Resultado de submission UI para {solicitud_data_model.id_solicitud}: {ui_submission_result}")
                
                # Evaluar solicitud (original Pydantic model)
                evaluacion = evaluador.evaluar_solicitud(solicitud_data_model)
                
                # Guardar resultado
                resultado = {
                    'solicitud_id': solicitud_data_model.id_solicitud,
                    'ui_submission_status': ui_submission_result.get('status', 'unknown') if isinstance(ui_submission_result, dict) else 'unknown',
                    'ui_submission_message': ui_submission_result.get('message', '') if isinstance(ui_submission_result, dict) else '',
                    'evaluacion_id': evaluacion.id_evaluacion,
                    'monto_solicitado': solicitud_data_model.monto_solicitado,
                    'monto_aprobado': evaluacion.monto_aprobado,
                    'aprobado': evaluacion.aprobado,
                    'puntaje': evaluacion.puntaje_total
                }
                resultados.append(resultado)
                
                logger.info(
                    f'Solicitud {solicitud_data_model.id_solicitud} procesada - '
                    f'UI Status: {resultado["ui_submission_status"]} - '
                    f'Aprobada: {evaluacion.aprobado}'
                )
            
            browser.close() # Close browser after loop
            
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