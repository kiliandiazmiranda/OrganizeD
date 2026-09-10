# OrganizeD

Es una aplicación de escritorio para Windows diseñada para facilitar la gestión, organización y limpieza de archivos. Permite escanear carpetas, analizar el espacio de almacenamiento, identificar archivos duplicados y organizar el contenido de forma rápida y sencilla.

![Vista previa de la aplicación](assets/preview.PNG)

## Selección de carpetas

Después de seleccionar una carpeta, permite elegir qué partes se analizarán:

* **Escanear todo**: analiza toda la carpeta raíz seleccionada.
* **Seleccionar carpetas**: permite elegir carpetas específicas para el escaneo.
* Las carpetas se muestran de forma desplegable para evitar cargar todo el árbol de directorios de una sola vez.
* Es posible seleccionar una carpeta completa o desplegarla para seleccionar únicamente una de sus subcarpetas.
* Las carpetas que no hayan sido seleccionadas no se recorren ni se analizan.

Al organizar los archivos por tipo, se elimina únicamente las carpetas que hayan quedado completamente vacías. **La carpeta raíz seleccionada nunca se elimina.**

## Detección de duplicados

Identifica duplicados mediante un proceso de verificación progresivo, no solo por nombre, extensión o tamaño.

1. **Agrupación por tamaño:** se agrupan los archivos que tienen el mismo tamaño.
2. **Cálculo de SHA-256:** únicamente los archivos candidatos con el mismo tamaño son procesados mediante SHA-256.
3. **Agrupación por SHA-256:** los archivos con el mismo hash se agrupan como posibles duplicados.
4. **Comparación byte a byte:** finalmente, se compara el contenido de los archivos para confirmar que sean idénticos.

## 📁 Estructura del proyecto

```text
OrganizeD/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   └── constants.py              # Constantes utilizadas por la aplicación
│   ├── models/
│   │   ├── __init__.py
│   │   └── file_info.py              # Modelo con información y propiedades de los archivos
│   ├── services/
│   │   ├── __init__.py
│   │   ├── duplicates.py             # Detección y gestión de archivos duplicados
│   │   ├── organizer.py              # Organización y movimiento de archivos
│   │   ├── scanner.py                # Escaneo y análisis de carpetas y archivos
│   │   └── types.py                  # Tipos y definiciones utilizadas por los servicios
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── folder_scope_dialog.py    # Diálogo para seleccionar las carpetas a procesar
│   │   ├── main_window.py            # Ventana principal y lógica de la interfaz
│   │   └── styles.py                 # Estilos y configuración visual de la interfaz
│   └── __init__.py                   # Inicialización del paquete principal
├── assets/
│   ├── logo.png                      # Logotipo de la aplicación
│   ├── OrganizeD.ico                 # Icono del ejecutable
│   └── preview.png                   # Imagen de vista previa de la aplicación
├── .gitattributes                    # Configuración de atributos para Git
├── .gitignore                        # Archivos y carpetas excluidos del control de versiones
├── OrganizeD.spec                    # Configuración para generar el ejecutable
├── README.md                         # Documentación y descripción del proyecto
├── requirements.txt                  # Dependencias de Python utilizadas por el proyecto
├── main.py                           # Punto de entrada de la aplicación
└── run.bat                           # Script para ejecutar la aplicación en Windows
```

## Ejecución

### Opción 1: manual

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Opción 2: ejecutable .bat

Haz doble clic en:

```cmd
run.bat
```
El script se encarga automáticamente de:
- Crear el entorno virtual .venv si no existe.
- Instalar las dependencias de requirements.txt.
- Ejecutar main.py.

## 📄 Licencia

Este proyecto está distribuido bajo la **MIT License**.

Consulta [`LICENSE`](./LICENSE) para los términos completos.

---

## 📬 Contacto

**Kilian Diaz Miranda**

* LinkedIn: https://www.linkedin.com/in/kiliandiazmiranda/
* Correo: [kiliandiazmiranda@outlook.com](mailto:kiliandiazmiranda@outlook.com)