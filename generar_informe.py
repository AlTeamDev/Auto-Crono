# generar_informe.py
from utils.estadisticas import Estadisticas
import os
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s: %(message)s',
                    handlers=[
                        logging.StreamHandler()
                    ])

def generar_informe():
    """Generar informe de estadísticas"""
    estadisticas = Estadisticas()
    ruta_informe = estadisticas.generar_informe()
    
    logging.info(f"Informe generado en: {ruta_informe}")
    
    # Abrir el informe en el navegador predeterminado
    if os.name == 'nt':  # Windows
        os.system(f'start {ruta_informe}')
    elif os.name == 'posix':  # macOS o Linux
        os.system(f'open {ruta_informe}')
    
    return ruta_informe

if __name__ == "__main__":
    generar_informe()