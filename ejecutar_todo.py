# ejecutar_todo.py
from playwright.sync_api import sync_playwright
import json
import logging
import time
import os
from modulos.identificacion import IdentificacionGeneral
from modulos.direcciones import Direcciones
from modulos.institucion import Institucion
from utils.estadisticas import Estadisticas

# Configurar logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s: %(message)s',
                    handlers=[
                        logging.FileHandler('caep_navegacion.log'),
                        logging.StreamHandler()
                    ])

def cargar_configuracion(archivo):
    """Cargar configuración desde archivo JSON"""
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Error cargando configuración: {e}")
        return None

def ejecutar_todo():
    """Ejecutar todos los módulos y generar informe"""
    # Tiempo de inicio
    tiempo_inicio_total = time.time()
    
    # Cargar configuraciones
    config_cliente = cargar_configuracion('config/config_cliente.json')
    config_direccion = cargar_configuracion('config/config_direccion.json')
    config_institucion = cargar_configuracion('config/config_institucion.json')
    
    if not all([config_cliente, config_direccion, config_institucion]):
        logging.error("Error en archivos de configuración")
        return False
    
    resultados = {
        "identificacion": {"exito": False, "tiempo": 0},
        "direcciones": {"exito": False, "tiempo": 0},
        "institucion": {"exito": False, "tiempo": 0}
    }
    
    # Ejecutar módulos
    with sync_playwright() as playwright:
        # Identificación General
        try:
            identificacion = IdentificacionGeneral(playwright, config_cliente)
            resultados["identificacion"]["exito"], resultados["identificacion"]["tiempo"] = identificacion.ejecutar()
        except Exception as e:
            logging.error(f"Error en identificación: {e}")
        
        # Direcciones
        try:
            direcciones = Direcciones(playwright, config_direccion)
            resultados["direcciones"]["exito"], resultados["direcciones"]["tiempo"] = direcciones.ejecutar()
        except Exception as e:
            logging.error(f"Error en direcciones: {e}")
        
        # Institución
        try:
            institucion = Institucion(playwright, config_institucion)
            resultados["institucion"]["exito"], resultados["institucion"]["tiempo"] = institucion.ejecutar()
        except Exception as e:
            logging.error(f"Error en institución: {e}")
    
    # Calcular tiempo total
    tiempo_total = time.time() - tiempo_inicio_total
    
    # Mostrar resumen en consola
    logging.info("-" * 50)
    logging.info("RESUMEN DE EJECUCIÓN")
    logging.info("-" * 50)
    logging.info(f"Identificación: {'✅ ÉXITO' if resultados['identificacion']['exito'] else '❌ FALLO'} - {resultados['identificacion']['tiempo']:.2f}s")
    logging.info(f"Direcciones: {'✅ ÉXITO' if resultados['direcciones']['exito'] else '❌ FALLO'} - {resultados['direcciones']['tiempo']:.2f}s")
    logging.info(f"Institución: {'✅ ÉXITO' if resultados['institucion']['exito'] else '❌ FALLO'} - {resultados['institucion']['tiempo']:.2f}s")
    logging.info("-" * 50)
    logging.info(f"Tiempo total: {tiempo_total:.2f}s")
    
    # Generar informe
    estadisticas = Estadisticas()
    ruta_informe = estadisticas.generar_informe()
    
    logging.info(f"Informe generado en: {ruta_informe}")
    
    # Abrir el informe en el navegador predeterminado (solo en Windows)
    if os.name == 'nt':
        os.system(f'start {ruta_informe}')
    elif os.name == 'posix':
        os.system(f'open {ruta_informe}')
    
    return True

if __name__ == "__main__":
    ejecutar_todo()