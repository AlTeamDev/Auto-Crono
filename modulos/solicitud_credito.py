    def ejecutar_pruebas(self, num_escenarios=5):
        """Ejecutar múltiples escenarios de prueba"""
        resultados = []
        
        # Usar sync_playwright como contexto
        with sync_playwright() as playwright:
            for i in range(num_escenarios):
                try:
                    self.logger.info(f"\n--- Generando Escenario {i+1} ---")
                    escenario = self.generar_escenario_aleatorio()
                    resultado = self.solicitar_credito(escenario, playwright)
                    resultados.append(resultado)
                except Exception as e:
                    self.logger.error(f"Error en Escenario {i+1}: {e}")
                    # No detener la ejecución si un escenario falla
                    continue
        
        return resultados
