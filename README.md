# Gestión de inventario · TechZone

Aplicación desarrollada con Python y Streamlit para el examen práctico del Tema 2. Permite consultar un inventario de productos, registrar nuevas entradas, filtrar los datos y visualizarlos mediante gráficos.

## Cómo ejecutar la aplicación

Desde la carpeta del proyecto, instala las dependencias:

```bash
python -m pip install streamlit pandas matplotlib openpyxl
```

Inicia la aplicación:

```bash
python -m streamlit run app.py
```

## Archivos del proyecto

| Archivo | Descripción |
|---|---|
| `app.py` | Código de la aplicación Streamlit. |
| `InventarioTechZone.xlsx` | Inventario inicial. Debe estar en la misma carpeta que `app.py`. |
| `InventarioTechZone_actualizado.xlsx` | Archivo que genera la aplicación al guardar cambios. |