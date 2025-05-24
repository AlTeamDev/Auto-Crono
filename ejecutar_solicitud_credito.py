# ejecutar_solicitud_credito.py
from modulos.solicitud_credito import SolicitudCredito
import logging
import sys

def configurar_logging():
    """Configurar logging para la ejecución"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s: %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('logs/caep_credito/ejecucion_solicitud_credito.log')
        ]
    )

def main():
    """Punto de entrada principal para ejecución de solicitudes de crédito"""
    try:
        # Configurar logging
        configurar_logging()
        logging.info("Iniciando ejecución de Solicitud de Crédito")

        # Inicializar y ejecutar solicitudes de crédito
        solicitud_credito = SolicitudCredito()
        
        # Ejecutar pruebas
        resultados = solicitud_credito.ejecutar_pruebas(num_escenarios=5)
        
        # Imprimir resumen
        print("\n--- Resumen de Solicitudes de Crédito ---")
        for i, resultado in enumerate(resultados, 1):
            print(f"Escenario {i}:")
            print(f"  Producto: {resultado['producto']['nombre']}")
            print(f"  Motivo: {resultado['motivo']['nombre']}")
            print(f"  Monto: ${resultado['monto_solicitado']}")
            print(f"  Forma de Pago: {resultado['forma_pago']['nombre']}")
            print()

        logging.info("Ejecución completada exitosamente")

    except Exception as e:
        logging.error(f"Error en ejecución principal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
