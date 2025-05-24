# CAEP - Automatización de Registro de Cliente

## Descripción
Este proyecto automatiza el registro de clientes en el sistema CAEP, dividiendo el proceso en varios scripts:

1. Identificación General
2. Direcciones
3. Institución

## Requisitos Previos
- Python 3.8+
- Playwright
- Bibliotecas: 
  ```
  pip install playwright
  playwright install
  ```

## Archivos del Proyecto
- `identificacion_general.py`: Script para completar datos generales del cliente
- `config.json`: Configuración para datos generales
- `direcciones_script_detallado.py`: Script para completar direcciones
- `config_direcciones.json`: Configuración para direcciones
- `institucion_script.py`: Script para completar datos de institución
- `config_institucion.json`: Configuración para institución

## Configuración
Antes de ejecutar los scripts, configure los archivos JSON con los datos correspondientes:

### Configuración General (`config.json`)
- Datos personales
- Credenciales de acceso
- Información básica del cliente

### Configuración de Direcciones (`config_direcciones.json`)
- Datos de la dirección
- Códigos de región, provincia, comuna
- Tipo de dirección

### Configuración de Institución (`config_institucion.json`)
- Datos de la institución
- Información laboral
- Montos de haberes

## Ejecución
Ejecute los scripts en el siguiente orden:
1. Identificación General
2. Direcciones
3. Institución

```bash
python identificacion_general.py
python direcciones_script_detallado.py
python institucion_script.py
```

## Consideraciones
- Asegúrese de tener los permisos adecuados
- Verifique los datos antes de ejecutar
- Los scripts generan logs para seguimiento

## Solución de Problemas
- Revise los archivos de log generados
- Verifique las credenciales y configuraciones
- Asegúrese de tener la última versión de Playwright

## Notas de Seguridad
- No comparta archivos de configuración con credenciales
- Use variables de entorno para datos sensibles
- Mantenga actualizadas las dependencias

## Contribuciones
Las contribuciones son bienvenidas. Por favor, abra un issue o envíe un pull request.

## Licencia
[Especificar la licencia del proyecto]