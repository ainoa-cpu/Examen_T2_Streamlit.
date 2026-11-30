from datetime import date

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


def generar_codigo_unico(fecha_ingreso, codigos_existentes):
    prefijo = f"PR-{fecha_ingreso:%y%m%d}"
    numero = 1
    codigo = f"{prefijo}-{numero:06d}"

    while codigo in codigos_existentes:
        numero += 1
        codigo = f"{prefijo}-{numero:06d}"

    return codigo


st.title("Gestión de inventario · TechZone")

# Preguntas 1 y 2. Carga del inventario y conversión de fechas
archivo_original = "InventarioTechZone.xlsx"
archivo_actualizado = "InventarioTechZone_actualizado.xlsx"

try:
    inventario = pd.read_excel(archivo_original)
except FileNotFoundError:
    st.error(
        "**No hemos podido cargar el inventario de TechZone.**\n\n"
        "Comprueba que el archivo `InventarioTechZone.xlsx` esté en la misma "
        "carpeta que `app.py`. Cuando esté ahí, recarga esta página."
    )
    st.stop()

try:
    inventario = pd.read_excel(archivo_actualizado)
except FileNotFoundError:
    pass

inventario["FechaIngreso"] = pd.to_datetime(inventario["FechaIngreso"])
categorias = ["Laptop", "Monitor", "Accesorio", "Periférico", "Componente"]

# Preguntas 8 y 9. Registro y estado del producto
st.header("Registro de productos")

nombre = st.text_input("Nombre del producto").strip()
categoria_nueva = st.selectbox("Categoría del nuevo producto", categorias)
precio_nuevo = st.number_input("Precio unitario", value=0.0, step=0.01)
stock_nuevo = st.number_input("Stock disponible", value=0, step=1)
fecha_ingreso = st.date_input("Fecha de ingreso", value=date.today())
descontinuado = st.checkbox("Marcar como descontinuado")

if descontinuado:
    estado_nuevo = "Descontinuado"
elif stock_nuevo == 0:
    estado_nuevo = "Agotado"
elif stock_nuevo < 5:
    estado_nuevo = "Crítico"
else:
    estado_nuevo = "Disponible"

if stock_nuevo >= 0:
    st.write(f"**Estado del producto:** {estado_nuevo}")

if st.button("Registrar producto"):
    if not nombre:
        st.error("Escribe el nombre del producto para poder registrarlo.")
    elif precio_nuevo <= 0:
        st.error("Introduce un precio unitario mayor que cero.")
    elif stock_nuevo < 0:
        st.error("El stock debe ser cero o mayor.")
    elif fecha_ingreso > date.today():
        st.error("La fecha de ingreso debe ser hoy o una fecha anterior.")
    else:
        codigo = generar_codigo_unico(fecha_ingreso, inventario["Codigo"].tolist())

        producto_nuevo = pd.DataFrame([{
            "Codigo": codigo,
            "Producto": nombre,
            "Categoria": categoria_nueva,
            "Precio": precio_nuevo,
            "Stock": stock_nuevo,
            "FechaIngreso": pd.to_datetime(fecha_ingreso),
            "Estado": estado_nuevo,
        }])

        inventario_actualizado = pd.concat(
            [inventario, producto_nuevo], ignore_index=True
        )

        try:
            inventario_actualizado.to_excel(archivo_actualizado, index=False)
        except OSError:
            st.error(
                "No se pudo guardar el producto. Si tienes abierto el archivo "
                "InventarioTechZone_actualizado.xlsx, ciérralo y vuelve a intentarlo."
            )
        else:
            inventario = inventario_actualizado
            st.success(f"Producto registrado correctamente. Código: {codigo}")

# Pregunta 10. Cálculos del inventario
fecha_actual = pd.to_datetime(date.today())
fechas_ingreso = inventario["FechaIngreso"].dt.normalize()

inventario["ValorTotal"] = inventario["Precio"] * inventario["Stock"]
inventario["MargenGanancia"] = inventario["Precio"] * 0.12
inventario["DiasEnInventario"] = (fecha_actual - fechas_ingreso).dt.days

# Preguntas 3 a 7. Filtros del inventario
st.header("Filtros del inventario")

categorias_seleccionadas = st.multiselect(
    "Selecciona una o varias categorías",
    categorias,
    default=categorias,
)

estados = ["Todos", "Disponible", "Agotado", "Descontinuado", "Crítico"]
estado_seleccionado = st.selectbox("Selecciona el estado del producto", estados)

precio_minimo = float(inventario["Precio"].min())
precio_maximo = float(inventario["Precio"].max())

precio_desde, precio_hasta = st.slider(
    "Selecciona el rango de precios",
    min_value=precio_minimo,
    max_value=precio_maximo,
    value=(precio_minimo, precio_maximo),
)

busqueda = st.text_input("Buscar por nombre o palabra clave").strip()

inventario_filtrado = inventario[
    inventario["Categoria"].isin(categorias_seleccionadas)
]

if estado_seleccionado != "Todos":
    inventario_filtrado = inventario_filtrado[
        inventario_filtrado["Estado"] == estado_seleccionado
    ]

inventario_filtrado = inventario_filtrado[
    (inventario_filtrado["Precio"] >= precio_desde)
    & (inventario_filtrado["Precio"] <= precio_hasta)
]

if busqueda:
    coincidencias = inventario_filtrado["Producto"].str.contains(
        busqueda, case=False, regex=False, na=False
    )
    inventario_filtrado = inventario_filtrado[coincidencias]

activar_stock = st.checkbox("Filtrar por stock mínimo")

if activar_stock:
    stock_minimo = st.number_input("Stock mínimo", min_value=0, value=10, step=1)
    inventario_filtrado = inventario_filtrado[
        inventario_filtrado["Stock"] >= stock_minimo
    ]

st.dataframe(inventario_filtrado)

# Pregunta 11. Gráficos del inventario
st.header("Gráficos del inventario")

if inventario_filtrado.empty:
    st.info("Ajusta los filtros para ver los gráficos.")
else:
    por_categoria = inventario_filtrado.groupby("Categoria")
    cantidad_por_categoria = por_categoria.size()
    valor_por_categoria = por_categoria["ValorTotal"].sum()

    fig, (ax_barras, ax_circular) = plt.subplots(1, 2, figsize=(12, 5))

    ax_barras.bar(cantidad_por_categoria.index, cantidad_por_categoria.values)
    ax_barras.set_title("Cantidad de productos por categoría")
    ax_barras.set_ylabel("Número de productos")
    ax_barras.tick_params(axis="x", labelrotation=30)

    ax_circular.set_title("Valor total por categoría")
    valores_positivos = valor_por_categoria[valor_por_categoria > 0]

    if valores_positivos.empty:
        ax_circular.text(
            0.5,
            0.5,
            "El inventario filtrado tiene un valor total de 0.",
            ha="center",
        )
        ax_circular.set_axis_off()
    else:
        ax_circular.pie(
            valores_positivos.values,
            labels=valores_positivos.index,
            autopct="%.1f%%",
        )

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    top_5 = inventario_filtrado.sort_values(
        "ValorTotal", ascending=False
    ).head(5)

    posiciones = range(len(top_5))
    etiquetas = top_5["Producto"] + " · " + top_5["Codigo"]

    fig_top, ax_top = plt.subplots(figsize=(10, 4))
    ax_top.barh(posiciones, top_5["ValorTotal"])
    ax_top.set_yticks(posiciones)
    ax_top.set_yticklabels(etiquetas)
    ax_top.invert_yaxis()
    ax_top.set_title("TOP 5 de productos por valor total")
    ax_top.set_xlabel("Valor total")
    fig_top.tight_layout()

    st.pyplot(fig_top)
    plt.close(fig_top)