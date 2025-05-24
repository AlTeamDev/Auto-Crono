# utils/estadisticas.py
import json
import logging
import matplotlib.pyplot as plt
import os
from datetime import datetime

class Estadisticas:
    def __init__(self, ruta_archivo='stats/resultados.json'):
        self.ruta_archivo = ruta_archivo
        self.resultados = self._cargar_resultados()
        
        # Crear directorios si no existen
        os.makedirs(os.path.dirname(self.ruta_archivo), exist_ok=True)
    
    def _cargar_resultados(self):
        """Cargar resultados existentes o crear estructura nueva"""
        try:
            with open(self.ruta_archivo, 'r', encoding='utf-8') as archivo:
                return json.load(archivo)
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "ejecuciones": [],
                "resumen": {
                    "total": 0,
                    "exitosos": 0,
                    "fallidos": 0,
                    "modulos": {
                        "identificacion": {"exitosos": 0, "fallidos": 0},
                        "direcciones": {"exitosos": 0, "fallidos": 0},
                        "institucion": {"exitosos": 0, "fallidos": 0}
                    }
                }
            }
    
    def registrar_ejecucion(self, modulo, exito, tiempo_ejecucion, detalles=None):
        """Registrar resultado de una ejecución"""
        ejecucion = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modulo": modulo,
            "exito": exito,
            "tiempo_ejecucion": tiempo_ejecucion,
            "detalles": detalles or {}
        }
        
        # Actualizar estadísticas
        self.resultados["ejecuciones"].append(ejecucion)
        self.resultados["resumen"]["total"] += 1
        
        if exito:
            self.resultados["resumen"]["exitosos"] += 1
            self.resultados["resumen"]["modulos"][modulo]["exitosos"] += 1
        else:
            self.resultados["resumen"]["fallidos"] += 1
            self.resultados["resumen"]["modulos"][modulo]["fallidos"] += 1
        
        # Guardar resultados
        self._guardar_resultados()
        
        return ejecucion
    
    def _guardar_resultados(self):
        """Guardar resultados en archivo JSON"""
        with open(self.ruta_archivo, 'w', encoding='utf-8') as archivo:
            json.dump(self.resultados, archivo, indent=4)
    
    def generar_informe(self, ruta_salida='stats/informe'):
        """Generar informe de estadísticas con gráficos"""
        os.makedirs(ruta_salida, exist_ok=True)
        
        # Crear gráficos
        self._generar_grafico_torta(ruta_salida)
        self._generar_grafico_barras(ruta_salida)
        self._generar_grafico_tiempo(ruta_salida)
        
        # Generar informe HTML
        self._generar_html(ruta_salida)
        
        logging.info(f"Informe generado en {ruta_salida}")
        return f"{ruta_salida}/informe.html"
    
    def _generar_grafico_torta(self, ruta_salida):
        """Generar gráfico de torta de éxitos vs fracasos"""
        datos = [self.resultados["resumen"]["exitosos"], self.resultados["resumen"]["fallidos"]]
        etiquetas = ['Exitosos', 'Fallidos']
        colores = ['#4CAF50', '#F44336']
        
        plt.figure(figsize=(8, 6))
        plt.pie(datos, labels=etiquetas, colors=colores, autopct='%1.1f%%', startangle=90)
        plt.axis('equal')
        plt.title('Resultados de Ejecuciones')
        plt.savefig(f"{ruta_salida}/torta_resultados.png")
        plt.close()
    
    def _generar_grafico_barras(self, ruta_salida):
        """Generar gráfico de barras por módulo"""
        modulos = list(self.resultados["resumen"]["modulos"].keys())
        exitosos = [self.resultados["resumen"]["modulos"][m]["exitosos"] for m in modulos]
        fallidos = [self.resultados["resumen"]["modulos"][m]["fallidos"] for m in modulos]
        
        plt.figure(figsize=(10, 6))
        x = range(len(modulos))
        ancho = 0.35
        
        plt.bar([i - ancho/2 for i in x], exitosos, ancho, label='Exitosos', color='#4CAF50')
        plt.bar([i + ancho/2 for i in x], fallidos, ancho, label='Fallidos', color='#F44336')
        
        plt.xlabel('Módulos')
        plt.ylabel('Cantidad')
        plt.title('Resultados por Módulo')
        plt.xticks(x, [m.capitalize() for m in modulos])
        plt.legend()
        plt.savefig(f"{ruta_salida}/barras_modulos.png")
        plt.close()
    
    def _generar_grafico_tiempo(self, ruta_salida):
        """Generar gráfico de tiempo de ejecución"""
        if not self.resultados["ejecuciones"]:
            return
            
        # Tomar las últimas 20 ejecuciones
        ultimas = self.resultados["ejecuciones"][-20:]
        fechas = [e["fecha"] for e in ultimas]
        tiempos = [e["tiempo_ejecucion"] for e in ultimas]
        modulos = [e["modulo"] for e in ultimas]
        
        colores = {
            "identificacion": "#2196F3",
            "direcciones": "#FF9800", 
            "institucion": "#9C27B0"
        }
        
        puntos_color = [colores.get(m, "#000000") for m in modulos]
        
        plt.figure(figsize=(12, 6))
        plt.scatter(range(len(fechas)), tiempos, c=puntos_color)
        plt.plot(range(len(fechas)), tiempos, color='#CCCCCC', linestyle='--')
        
        plt.xlabel('Ejecuciones recientes')
        plt.ylabel('Tiempo (segundos)')
        plt.title('Tiempo de Ejecución')
        plt.xticks(range(len(fechas)), [f[-8:] for f in fechas], rotation=45)
        
        # Leyenda manual
        from matplotlib.lines import Line2D
        leyenda_elementos = [Line2D([0], [0], marker='o', color='w', markerfacecolor=v, label=k.capitalize(), markersize=10) 
                            for k, v in colores.items()]
        plt.legend(handles=leyenda_elementos)
        
        plt.tight_layout()
        plt.savefig(f"{ruta_salida}/tiempo_ejecucion.png")
        plt.close()
    
    def _generar_html(self, ruta_salida):
        """Generar informe HTML con estadísticas y gráficos"""
        resumen = self.resultados["resumen"]
        
        # Calcular tasas de éxito
        tasa_exito = (resumen["exitosos"] / resumen["total"]) * 100 if resumen["total"] > 0 else 0
        
        # Obtener últimas 10 ejecuciones
        ultimas = self.resultados["ejecuciones"][-10:]
        
        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Informe RPA CAEP</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }}
                h1, h2, h3 {{ color: #333; }}
                .resumen {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                .graficos {{ display: flex; flex-wrap: wrap; gap: 20px; margin-bottom: 20px; }}
                .grafico {{ flex: 1; min-width: 300px; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
                tr:hover {{ background-color: #f5f5f5; }}
                .exito {{ color: green; }}
                .fallo {{ color: red; }}
                .fecha {{ color: #666; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <h1>Informe de Automatización CAEP</h1>
            <div class="resumen">
                <h2>Resumen</h2>
                <p>Total ejecuciones: <strong>{resumen["total"]}</strong></p>
                <p>Ejecuciones exitosas: <strong class="exito">{resumen["exitosos"]}</strong></p>
                <p>Ejecuciones fallidas: <strong class="fallo">{resumen["fallidos"]}</strong></p>
                <p>Tasa de éxito: <strong>{tasa_exito:.2f}%</strong></p>
            </div>
            
            <div class="graficos">
                <div class="grafico">
                    <h3>Resultados Generales</h3>
                    <img src="torta_resultados.png" alt="Gráfico de resultados" width="100%">
                </div>
                <div class="grafico">
                    <h3>Resultados por Módulo</h3>
                    <img src="barras_modulos.png" alt="Gráfico por módulos" width="100%">
                </div>
            </div>
            
            <div class="grafico">
                <h3>Tiempo de Ejecución</h3>
                <img src="tiempo_ejecucion.png" alt="Gráfico de tiempo" width="100%">
            </div>
            
            <h2>Últimas Ejecuciones</h2>
            <table>
                <tr>
                    <th>Fecha</th>
                    <th>Módulo</th>
                    <th>Resultado</th>
                    <th>Tiempo (s)</th>
                </tr>
        """
        
        for e in reversed(ultimas):
            resultado = '<span class="exito">Exitoso</span>' if e["exito"] else '<span class="fallo">Fallido</span>'
            html += f"""
                <tr>
                    <td class="fecha">{e["fecha"]}</td>
                    <td>{e["modulo"].capitalize()}</td>
                    <td>{resultado}</td>
                    <td>{e["tiempo_ejecucion"]:.2f}</td>
                </tr>
            """
        
        html += """
            </table>
            
            <p style="margin-top: 30px; color: #666; font-size: 0.8em;">
                Generado automáticamente por el sistema de estadísticas RPA CAEP.
            </p>
        </body>
        </html>
        """
        
        with open(f"{ruta_salida}/informe.html", 'w', encoding='utf-8') as archivo:
            archivo.write(html)