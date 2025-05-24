# modulos/navegacion.py
import time
import logging
import asyncio
import os  # Import the os module
from datetime import datetime
from utils.estadisticas import Estadisticas
import traceback

class BaseNavegador:
    def __init__(self, playwright, config, modulo):
        self.playwright = playwright
        self.config = config
        self.modulo = modulo
        self.navegador = None
        self.contexto = None
        self.pagina = None
        self.tiempo_inicio = None
        self.estadisticas = Estadisticas()
        
    async def iniciar(self):
        """Iniciar navegador y medir tiempo de inicio"""
        self.tiempo_inicio = time.time()
        self.navegador = await self.playwright.chromium.launch(headless=False)
        self.contexto = await self.navegador.new_context()
        self.pagina = await self.contexto.new_page()
        return self.pagina
        
    async def finalizar(self, exito=True, detalles=None):
        """Finalizar navegación y registrar estadísticas"""
        tiempo_total = time.time() - self.tiempo_inicio
        
        # Registrar en estadísticas
        self.estadisticas.registrar_ejecucion(
            modulo=self.modulo,
            exito=exito,
            tiempo_ejecucion=tiempo_total,
            detalles=detalles
        )
        
        # Cerrar navegador
        if self.contexto:
            await self.contexto.close()
        if self.navegador:
            await self.navegador.close()
            
        return exito, tiempo_total
    
    async def iniciar_sesion(self):
        """Función para iniciar sesión en CAEP"""
        # Navegar a la página de login
        await self.pagina.goto("https://caep.cronodemo.cl/login.aspx")

        # Get credentials from environment variables
        caep_user = os.environ.get("CAEP_USER")
        caep_password = os.environ.get("CAEP_PASSWORD")

        if not caep_user or not caep_password:
            raise ValueError("Environment variables CAEP_USER and CAEP_PASSWORD must be set.")
        
        # Inicio de sesión
        await self.pagina.fill("#LoginUser_UserName", caep_user)
        await self.pagina.fill("#LoginUser_Password", caep_password)
        await self.pagina.click("#LoginUser_LoginButton")
        
        # Esperar a que cargue la página
        await self.pagina.wait_for_load_state('networkidle')
        
        logging.info("Sesión iniciada correctamente")
    
    async def navegar_a_identificacion(self):
        """Navega al módulo de identificación general"""
        # Expandir menú de Cliente
        await self.pagina.evaluate("""
        const labelCliente = document.querySelector('label[for="x1"]');
        if (labelCliente) {
            const checkboxCliente = document.getElementById('x1');
            if (checkboxCliente) {
                checkboxCliente.checked = true;
            }
        }
        """)
        
        logging.info("Menú de Cliente expandido")
        
        # Navegar a Identificación General
        await self.pagina.evaluate("""
        const enlaceIdentificacion = document.querySelector('a[onclick*="cli_identificacion_general.aspx"]');
        if (enlaceIdentificacion) {
            fn_carga_iframe(enlaceIdentificacion, 'wCliente/cli_identificacion_general.aspx');
        }
        """)
        
        # Esperar a que el iframe se cargue
        await self.pagina.wait_for_timeout(2000)
        
        logging.info("Navegación a Identificación General completada")
    
    async def buscar_cliente(self, rut=None):
        """Busca un cliente por RUT"""
        if rut is None:
            rut = self.config['cliente']['rut']
            
        # Cambiar al iframe de contenido
        iframe_contenido = self.pagina.frame_locator("iframe[name='ifr_contenido']")
        
        # Ingresar RUT
        await iframe_contenido.get_by_role("textbox", name="Rut del Cliente").fill(rut)
        
        logging.info(f"Buscando cliente con RUT: {rut}")
        
        # Consultar
        await iframe_contenido.get_by_text("Consultar").click()
        
        # Esperar a que se cargue
        await self.pagina.wait_for_timeout(1000)
        
        return iframe_contenido
    
    async def ejecutar(self):
        """Método base para ejecutar la automatización"""
        exito = False
        detalles = {}
        
        try:
            # Iniciar navegador
            await self.iniciar()
            
            # Iniciar sesión
            await self.iniciar_sesion()
            
            # Ejecutar lógica específica del módulo
            await self._ejecutar_modulo()
            
            exito = True
            detalles["mensaje"] = f"Proceso de {self.modulo} completado exitosamente"
            logging.info(detalles["mensaje"])
            
        except Exception as e:
            detalles["error"] = str(e)
            detalles["traza"] = traceback.format_exc()
            logging.error(f"Error en {self.modulo}: {e}")
            
        finally:
            # Finalizar y registrar estadísticas
            return await self.finalizar(exito, detalles)
    
    async def _ejecutar_modulo(self):
        """Método a implementar en las clases hijas"""
        raise NotImplementedError("Esta función debe ser implementada en las clases derivadas")