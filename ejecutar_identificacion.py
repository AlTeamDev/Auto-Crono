from playwright.async_api import async_playwright
import asyncio
import sys
sys.path.append('.')

from utils.helpers import configurar_logger, cargar_config
from modulos.identificacion import IdentificacionGeneral

async def main():
    logger = configurar_logger("identificacion_main")  # Renombrado para claridad
    config = cargar_config()
    
    logger.info("Iniciando proceso de identificación general")
    
    async with async_playwright() as p:
        identificacion = IdentificacionGeneral(p, config)
        exito_proceso = False  # Bandera para el resultado
        try:
            # El método ejecutar de BaseNavegador ahora devuelve (exito, tiempo)
            exito_ejecucion, tiempo_ejecucion = await identificacion.ejecutar()
            if exito_ejecucion:
                logger.info(f"Proceso de identificación completado exitosamente en {tiempo_ejecucion:.2f}s")
                exito_proceso = True
            else:
                logger.error(f"Proceso de identificación falló. Tiempo de ejecución: {tiempo_ejecucion:.2f}s")
            
        except Exception as e:
            logger.error(f"Error crítico en la ejecución del proceso de identificación: {e}", exc_info=True)
            # La finalización y cierre del navegador ya están en BaseNavegador
            
        return exito_proceso

if __name__ == "__main__":
    asyncio.run(main())