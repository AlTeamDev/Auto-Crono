from playwright.async_api import async_playwright
import asyncio
import sys
sys.path.append('.')

from utils.helpers import configurar_logger, cargar_config
from modulos.navegacion import iniciar_sesion, navegar_a_identificacion, buscar_cliente
from modulos.institucion import llenar_institucion

async def main():
    logger = configurar_logger("institucion")
    config = cargar_config()
    
    logger.info("Iniciando proceso de registro de institución")
    
    async with async_playwright() as p:
        navegador = await p.chromium.launch(headless=False)
        pagina = await navegador.new_page()
        
        try:
            # Iniciar sesión
            logger.info("Iniciando sesión")
            await iniciar_sesion(pagina, config)
            
            # Navegar a identificación
            logger.info("Navegando a identificación general")
            await navegar_a_identificacion(pagina)
            
            # Buscar cliente
            logger.info(f"Buscando cliente con RUT: {config['cliente']['rut']}")
            iframe_contenido = await buscar_cliente(pagina, config['cliente']['rut'])
            
            # Navegar a Institución
            logger.info("Navegando a Institución")
            await iframe_contenido.get_by_role("link", name="Institución").click()
            
            # Esperar a que se cargue
            await pagina.wait_for_timeout(2000)
            
            # Llenar formulario de institución
            logger.info("Llenando formulario de institución")
            await llenar_institucion(iframe_contenido, config)
            
            # Tiempo para ver cambios
            await pagina.wait_for_timeout(3000)
            
            logger.info("Proceso de institución completado exitosamente")
            
        except Exception as e:
            logger.error(f"Error en el proceso: {e}")
        
        finally:
            await navegador.close()

if __name__ == "__main__":
    asyncio.run(main())