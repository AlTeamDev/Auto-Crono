import json
import logging
import traceback

def configurar_logger(nombre_archivo):
    """Configura y devuelve un logger"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s: %(message)s',
        handlers=[
            logging.FileHandler(f'caep_{nombre_archivo}.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger()

def cargar_config(ruta='config/config.json'):
    """Carga el archivo de configuración JSON"""
    try:
        with open(ruta, 'r', encoding='utf-8') as archivo:
            return json.load(archivo)
    except Exception as e:
        print(f"Error cargando configuración: {e}")
        raise