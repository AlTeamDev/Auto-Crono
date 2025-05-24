# modulos/direcciones.py
import logging
import traceback # Asegúrate de que traceback esté importado si lo usas en BaseNavegador
from modulos.navegacion import BaseNavegador

class Direcciones(BaseNavegador):
    def __init__(self, playwright, config):
        super().__init__(playwright, config, "direcciones")

    async def _llenar_formulario_direcciones(self, iframe_contenido):
        """Llena el formulario de dirección del cliente. Esta es la lógica de la función original."""
        # Acceder al iframe de la solapa
        iframe_solapa = iframe_contenido.frame_locator("#solapa_content")
        
        # Verificar si no hay direcciones registradas
        try:
            # Intenta hacer clic en el mensaje, si falla, es que hay direcciones o el mensaje no está.
            # Aumentar un poco el timeout por si la carga es lenta y usar click(timeout=...)
            await iframe_solapa.get_by_role("cell", name="El Cliente no tiene Direcciones Registradas.").click(timeout=5000)
            logging.info("Se hizo clic en 'El Cliente no tiene Direcciones Registradas.'")
        except Exception:
            # Si ya hay direcciones, o el elemento no se encuentra, hacer clic en el enlace de nueva dirección
            logging.info("No se encontró mensaje 'Sin direcciones' o ya existen. Intentando agregar nueva dirección.")
            # Esta parte puede necesitar ajuste si el enlace "Nueva Dirección" está siempre presente o si el flujo es diferente.
            # Si el botón/enlace para "Nueva Dirección" está siempre visible y es la acción deseada, puedes intentar hacer clic directamente.
            # Por ahora, asumimos que si lo anterior falla, el siguiente paso es buscar y hacer clic en un enlace para añadir.
            # El selector original era get_by_role("row", name=" Dirección Tipo Comuna Telé").get_by_role("link")
            # Este selector parece muy específico y podría ser frágil.
            # Sería mejor un selector más directo para "Nueva Dirección" si existe.
            # Ejemplo (si hay un botón con texto "Nueva Dirección"):
            # await iframe_solapa.get_by_role("button", name="Nueva Dirección").click()
            # O si es un enlace:
            # await iframe_solapa.get_by_role("link", name="Nueva Dirección").click()
            # Por ahora, mantendré el original, pero es un punto a revisar.
            try:
                await iframe_solapa.get_by_role("row", name=" Dirección Tipo Comuna Telé").get_by_role("link").click()
                logging.info("Se hizo clic en el enlace para agregar una nueva dirección (desde la fila).")
            except Exception as e_nueva_dir:
                logging.error(f"No se pudo hacer clic en el enlace para nueva dirección: {e_nueva_dir}")
                # Aquí podrías querer re-lanzar el error o manejarlo de otra forma si es crítico.
                raise # Opcional: re-lanzar si no se puede continuar
    
        # Seleccionar Tipo de Dirección
        await iframe_solapa.get_by_label("Tipo Dirección").select_option(self.config['direccion']['tipo_direccion'])
        
        # Ingresar Calle
        await iframe_solapa.get_by_role("textbox", name="Calle").fill(self.config['direccion']['calle'].upper())
        
        # Seleccionar opciones
        await iframe_solapa.get_by_label("Tipo Calle").select_option(self.config['direccion']['tipo_calle'])
        await iframe_solapa.get_by_label("Tipo Vivienda").select_option(self.config['direccion']['tipo_vivienda'])
        
        # Ingresar Número
        await iframe_solapa.get_by_role("textbox", name="Número").fill(self.config['direccion']['numero'])
        
        # Seleccionar ubicación
        await iframe_solapa.get_by_label("Región").select_option(self.config['direccion']['region'])
        await iframe_solapa.get_by_label("Provincia").select_option(self.config['direccion']['provincia'])
        await iframe_solapa.get_by_label("Comuna").select_option(self.config['direccion']['comuna'])
        
        # Seleccionar Condición
        await iframe_solapa.get_by_label("Condición").select_option(self.config['direccion']['condicion'])
        
        # Guardar cambios
        await iframe_solapa.get_by_text("Guardar", exact=True).click()
        logging.info("Formulario de dirección guardado.")

    async def _ejecutar_modulo(self):
        """Implementación específica para el módulo de direcciones, llamado por BaseNavegador.ejecutar()"""
        logging.info("Navegando a identificación general para acceder a direcciones")
        await self.navegar_a_identificacion()

        logging.info(f"Buscando cliente con RUT: {self.config['cliente']['rut']}")
        iframe_contenido = await self.buscar_cliente(self.config['cliente']['rut'])

        logging.info("Navegando a la pestaña Direcciones")
        await iframe_contenido.get_by_role("link", name="Direcciones", exact=True).click()
        
        # Esperar a que se cargue la sección de direcciones
        # Es mejor usar esperas explícitas para un elemento específico de la sección de direcciones si es posible
        await self.pagina.wait_for_timeout(3000) # Aumentado ligeramente, pero revisar si se puede mejorar.
        # Ejemplo de espera explícita:
        # await iframe_contenido.frame_locator("#solapa_content").get_by_label("Tipo Dirección").wait_for(timeout=10000)


        logging.info("Llenando formulario de dirección")
        await self._llenar_formulario_direcciones(iframe_contenido)

        # Tiempo para ver cambios, si es necesario para la observacion manual
        await self.pagina.wait_for_timeout(3000)
        logging.info("Lógica específica del módulo de direcciones completada.")

    # El método ejecutar() es heredado de BaseNavegador y llamará a _ejecutar_modulo()
    # No necesitas redefinirlo aquí a menos que quieras cambiar su comportamiento base.