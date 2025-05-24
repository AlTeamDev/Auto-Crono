# modulos/identificacion.py
import logging
import traceback
import asyncio
from modulos.navegacion import BaseNavegador

class IdentificacionGeneral(BaseNavegador):
    def __init__(self, playwright, config):
        super().__init__(playwright, config, "identificacion")
    
    async def _ejecutar_modulo(self):
        """Implementación específica para el módulo de identificación"""
        # Navegar a la sección de identificación
        await self.navegar_a_identificacion()
        
        # Buscar cliente
        iframe_contenido = await self.buscar_cliente()
        
        # Acceder al iframe de solapa
        iframe_solapa = iframe_contenido.frame_locator("#solapa_content")
        
        # Ingreso de datos personales
        await self._ingresar_datos_personales(iframe_solapa)
        
        # Guardar cambios
        await iframe_solapa.get_by_text("Guardar cambios »").click()
        logging.info("Cambios guardados correctamente")
        
        # Esperar un momento para confirmar
        await self.pagina.wait_for_timeout(2000)
    
    async def _ingresar_datos_personales(self, iframe_solapa):
        """Ingresa los datos personales del cliente"""
        # Nombres
        nombre_input = iframe_solapa.get_by_role("textbox", name="Nombres")
        await nombre_input.click()
        await nombre_input.fill("")
        await nombre_input.press("CapsLock")
        await nombre_input.fill(self.config['cliente']['nombres'])
        logging.info(f"Ingresado nombre: {self.config['cliente']['nombres']}")
        
        # Apellido Paterno
        apellido_paterno_input = iframe_solapa.get_by_role("textbox", name="Apellido Paterno")
        await apellido_paterno_input.click()
        await apellido_paterno_input.fill("")
        await apellido_paterno_input.press("CapsLock")
        await apellido_paterno_input.fill(self.config['cliente']['apellido_paterno'])
        logging.info(f"Ingresado apellido paterno: {self.config['cliente']['apellido_paterno']}")
        
        # Apellido Materno
        apellido_materno_input = iframe_solapa.get_by_role("textbox", name="Apellido Materno")
        await apellido_materno_input.click()
        await apellido_materno_input.fill("")
        await apellido_materno_input.press("CapsLock")
        await apellido_materno_input.fill(self.config['cliente']['apellido_materno'])
        logging.info(f"Ingresado apellido materno: {self.config['cliente']['apellido_materno']}")
        
        # Teléfono
        await iframe_solapa.get_by_role("textbox", name="Teléfono Móvil").fill(self.config['cliente']['telefono'])
        
        # Fecha de nacimiento
        await iframe_solapa.get_by_role("textbox", name="Fecha Nacimiento").fill(self.config['cliente']['fecha_nacimiento'])
        
        # Seleccionar opciones
        try:
            # Esperar a que el campo 'Actividad' esté disponible
            logging.info("Esperando que el campo 'Actividad' (select #ddl_actividad) esté disponible.")
            # Esperar a que el select esté presente y visible
            await iframe_solapa.locator("#ddl_actividad").wait_for(state="visible", timeout=30000)
            logging.info("Campo 'Actividad' está disponible.")
            
            # Tomar screenshot para depuración
            await self.pagina.screenshot(path="debug_actividad_disponible.png")
            
            # Intentar seleccionar la opción
            await iframe_solapa.get_by_label("Actividad").select_option(self.config['selecciones']['actividad'])
            logging.info(f"Seleccionada opción {self.config['selecciones']['actividad']} en Actividad")
            
        except Exception as e_actividad:
            logging.error(f"Error al seleccionar Actividad: {e_actividad}")
            # Tomar screenshot del error
            await self.pagina.screenshot(path="error_actividad.png")
            raise  # Relanzar la excepción para que sea manejada por el método padre
            
        # Continuar con los demás campos
        try:
            await iframe_solapa.get_by_role("textbox", name="Nº Cargas Fam.").fill(self.config['selecciones']['cargas_familiares'])
            await iframe_solapa.get_by_label("Nivel Educacional").select_option(self.config['selecciones']['nivel_educacional'])
            await iframe_solapa.get_by_label("Profesión").select_option(self.config['selecciones']['profesion'])
        except Exception as e_otros:
            logging.error(f"Error al llenar otros campos: {e_otros}")
            await self.pagina.screenshot(path="error_otros_campos.png")
            raise
        
        # Vencimiento de Cédula
        vencimiento_input = iframe_solapa.get_by_role("textbox", name="Vencimiento Cédula")
        await vencimiento_input.click()
        await vencimiento_input.fill(self.config['selecciones']['vencimiento_cedula'])
        
        # Más opciones
        await iframe_solapa.get_by_label("Género").select_option(self.config['selecciones']['genero'])
        await iframe_solapa.get_by_label("Origen Cliente").select_option(self.config['selecciones']['origen_cliente'])
        await iframe_solapa.get_by_label("Nacionalidad").select_option(self.config['selecciones']['nacionalidad'])
        await iframe_solapa.get_by_label("Estado Civil").select_option(self.config['selecciones']['estado_civil'])
        
        # Email
        await iframe_solapa.get_by_role("textbox", name="Email").fill(self.config['cliente']['email'])
        
        logging.info("Datos personales ingresados correctamente")