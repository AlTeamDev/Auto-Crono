# Sistema Integral de Gestión de Crédito

## Descripción
Este proyecto es un sistema integral para la automatización de la gestión de créditos. Abarca el flujo completo, desde la postulación y el registro de un cliente hasta la generación y evaluación de solicitudes de crédito. El sistema está diseñado de forma modular para permitir la ejecución de cada etapa de forma independiente o como un proceso unificado.

## Características Principales
- **Flujo Completo Automatizado**: Ejecuta todo el proceso de gestión de crédito con un solo comando.
- **Arquitectura Modular**: Los componentes del sistema (identificación, direcciones, solicitud, aprobación) están separados en módulos para mayor claridad y mantenibilidad.
- **Altamente Configurable**: Permite personalizar los datos de prueba, credenciales y parámetros de la solicitud a través de archivos JSON.
- **Automatización Web**: Utiliza Playwright para interactuar con interfaces web y automatizar tareas de registro.
- **Logging Detallado**: Genera logs para cada ejecución, facilitando el seguimiento y la depuración.

## Estructura del Proyecto
```
.
├── config/
│   ├── config.json             # Configuración principal (cliente, institución)
│   └── config_credito.json     # Configuración para solicitudes de crédito
├── logs/                       # Directorio para archivos de log
├── modulos/                    # Módulos principales del sistema
│   ├── aprobacion/
│   ├── postulacion/
│   └── solicitud_credito/
├── utils/                      # Funciones y utilidades compartidas
├── ejecutar_*.py               # Scripts para ejecutar módulos individuales
├── main.py                     # Punto de entrada para ejecutar el flujo completo
├── requirements.txt            # Dependencias del proyecto
└── readme.md                   # Este archivo
```

## Requisitos Previos
- Python 3.8+
- Git

## Instalación
1. **Clonar el repositorio:**
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd <NOMBRE_DEL_DIRECTORIO>
   ```

2. **Crear un entorno virtual (recomendado):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Instalar los navegadores de Playwright:**
   ```bash
   playwright install
   ```

## Configuración
Antes de ejecutar el sistema, es necesario configurar los datos de prueba en la carpeta `config/`:

1. **`config.json`**: Contiene los datos para el registro de un nuevo cliente.
   - `credenciales`: Usuario y contraseña para el acceso al sistema web.
   - `cliente`: Datos personales del cliente.
   - `direccion`: Información de la dirección del cliente.
   - `institucion`: Datos laborales y de la institución del cliente.

2. **`config_credito.json`**: Contiene los parámetros para generar y probar solicitudes de crédito.
   - `ruts_prueba`: Lista de RUTs para usar en las pruebas.
   - `productos`: Tipos de productos de crédito disponibles.
   - `motivos`: Motivos para solicitar un crédito.
   - `formas_pago`: Formas de pago disponibles.

## Uso
El sistema se puede ejecutar de dos maneras:

### 1. Flujo Completo
Para ejecutar el proceso completo de gestión de crédito (postulación, solicitud y evaluación), utiliza `main.py`:
```bash
python main.py
```

### 2. Módulos Individuales
También puedes ejecutar cada módulo de forma independiente utilizando los scripts `ejecutar_*.py`. Esto es útil para pruebas o para realizar tareas específicas.

- **Registrar datos de identificación:**
  ```bash
  python ejecutar_identificacion.py
  ```
- **Registrar direcciones:**
  ```bash
  python ejecutar_direcciones.py
  ```
- **Registrar institución:**
  ```bash
  python ejecutar_institucion.py
  ```
- **Generar una solicitud de crédito:**
  ```bash
  python ejecutar_solicitud_credito.py
  ```

## Logging
El sistema genera archivos de log para cada ejecución, los cuales se almacenan en el directorio `logs/`. Revisa estos archivos para hacer seguimiento del proceso y depurar posibles errores.

## Notas de Seguridad
- **No subir credenciales**: El archivo `config.json` contiene datos sensibles. Asegúrate de que no se incluya en commits públicos. Se recomienda el uso de variables de entorno o un sistema de gestión de secretos para entornos productivos.
- **Mantener dependencias actualizadas**: Ejecuta `pip install --upgrade -r requirements.txt` periódicamente para mantener las bibliotecas actualizadas y seguras.

## Contribuciones
Las contribuciones son bienvenidas. Para contribuir, por favor, abre un *issue* para discutir tu idea o envía un *pull request* con tus cambios.

## Licencia
[Especificar la licencia del proyecto]