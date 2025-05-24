from playwright.async_api import async_playwright
import asyncio
import sys
sys.path.append('.') # Mantén esto si es necesario para tus imports

from utils.helpers import configurar_logger, cargar_config
from modulos.direcciones import Direcciones # Importa la nueva clase Direcciones

async def main():
    logger = configurar_logger("direcciones_main") # Cambiado el nombre del logger para evitar colisión si se importa en otro lado
    # Carga la configuración general. La clase Direcciones accederá a las secciones necesarias.
    # Asegúrate que config.json tenga las secciones 'cliente', 'direccion' y 'credenciales' que BaseNavegador y Direcciones esperan.
    config = cargar_config('config/config.json') 
    
    logger.info("Iniciando proceso de registro de direcciones desde ejecutar_direcciones.py")
    
    async with async_playwright() as p:
        # Crear una instancia de la clase Direcciones
        # La instancia 'p' de playwright se pasa aquí.
        proceso_direcciones = Direcciones(p, config) 
        try:
            # Ejecutar el proceso. El método ejecutar() es de BaseNavegador.
            exito, tiempo = await proceso_direcciones.ejecutar() 
            if exito:
                logger.info(f"Proceso de direcciones completado. Tiempo total del navegador: {tiempo:.2f}s")
            else:
                logger.error("Proceso de direcciones falló.")
        except Exception as e:
            logger.error(f"Error crítico en la ejecución del proceso de direcciones: {e}", exc_info=True)
        # El cierre del navegador y el registro de estadísticas ahora lo maneja BaseNavegador.finalizar(),
        # que es llamado por BaseNavegador.ejecutar().

if __name__ == "__main__":
    asyncio.run(main())