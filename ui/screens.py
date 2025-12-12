import flet as ft
from datetime import datetime

# Models que creaste antes (asegúrate de la ruta)
from models.categoria_model import CategoriaModel
from models.transaccion_model import TransaccionModel
from models.presupuesto_model import PresupuestoModel
from models.alerta_model import AlertaModel

# Validadores y reportes
from validators import validar_monto, validar_fecha, limpiar_texto_numerico, validar_limite_presupuesto
from reports import exportar_transacciones_excel, exportar_transacciones_pdf, abrir_archivo

# Componentes reutilizables
from ui.components import (
    info_card,
    colored_badge,
    primary_button,
    danger_button,
    input_row,
    confirm_dialog,
    simple_toast
)


# Instancias de modelos (una por módulo)
categoria_model = CategoriaModel()
transaccion_model = TransaccionModel()
presupuesto_model = PresupuestoModel()
alerta_model = AlertaModel()


# ---------------------------
# Cada función devuelve un Control (Container/Column) para insertar en main.py
# ---------------------------

def dashboard_screen(page: ft.Page):
    # Datos iniciales - siempre obtener datos frescos de la base de datos
    db = transaccion_model.db if hasattr(transaccion_model, "db") else None
    
    # Obtener el mes actual desde la base de datos para asegurar consistencia
    if db:
        mes_actual = db.obtener_mes_actual()
        # Validar que el mes sea correcto (formato YYYY-MM)
        if not mes_actual or len(mes_actual) != 7 or mes_actual[4] != '-':
            mes_actual = datetime.now().strftime("%Y-%m")
    else:
        mes_actual = datetime.now().strftime("%Y-%m")
    
    # Obtener datos del mes actual
    resumen = db.obtener_resumen_mes_actual() if db else None
    saldo = db.obtener_saldo_actual() if db else None
    ultimas = transaccion_model.obtener_todas() or []

    # Cards de resumen
    ingresos = resumen["ingresos"] if resumen else 0.0
    gastos = resumen["gastos"] if resumen else 0.0
    saldo_val = saldo if saldo is not None else ingresos - gastos

    # Textos de las cards (para poder actualizarlos)
    texto_ingresos = ft.Text(f"${ingresos:,.2f}", size=24, weight="bold", color="white")
    texto_gastos = ft.Text(f"${gastos:,.2f}", size=24, weight="bold", color="white")
    texto_saldo = ft.Text(f"${saldo_val:,.2f}", size=24, weight="bold", color="white")

    card_ingresos = ft.Container(
        content=ft.Column([
            ft.Text("💰 Ingresos (mes)", size=14, color="white70"),
            texto_ingresos,
            ft.Text("Total ingresos del mes", size=11, color="white70"),
        ], spacing=6),
        width=260,
        padding=20,
        bgcolor="#388E3C",
        border_radius=12,
        shadow=ft.BoxShadow(color="#00000022", offset=ft.Offset(0, 3))
    )
    
    card_gastos = ft.Container(
        content=ft.Column([
            ft.Text("💸 Gastos (mes)", size=14, color="white70"),
            texto_gastos,
            ft.Text("Total gastos del mes", size=11, color="white70"),
        ], spacing=6),
        width=260,
        padding=20,
        bgcolor="#D32F2F",
        border_radius=12,
        shadow=ft.BoxShadow(color="#00000022", offset=ft.Offset(0, 3))
    )
    
    card_saldo = ft.Container(
        content=ft.Column([
            ft.Text("💵 Saldo actual", size=14, color="white70"),
            texto_saldo,
            ft.Text("Ingresos - Gastos", size=11, color="white70"),
        ], spacing=6),
        width=260,
        padding=20,
        bgcolor="#1976D2" if saldo_val >= 0 else "#D32F2F",
        border_radius=12,
        shadow=ft.BoxShadow(color="#00000022", offset=ft.Offset(0, 3))
    )
    
    card_row = ft.Row(
        [card_ingresos, card_gastos, card_saldo],
        alignment="spaceBetween",
        spacing=20
    )

    # Gráfico de barras: Ingresos vs Gastos mensuales
    datos_mensuales = db.obtener_ingresos_vs_gastos_mensuales(6) if db else []
    bar_chart_data = []
    if datos_mensuales:
        for dato in datos_mensuales:
            bar_chart_data.append(
                ft.BarChartGroup(
                    x=0,
                    bar_rods=[
                        ft.BarChartRod(
                            from_y=0,
                            to_y=float(dato['ingresos']),
                            width=20,
                            color=ft.Colors.GREEN,
                            tooltip=f"Ingresos: ${float(dato['ingresos']):,.2f}",
                            border_radius=0,
                        ),
                        ft.BarChartRod(
                            from_y=0,
                            to_y=float(dato['gastos']),
                            width=20,
                            color=ft.Colors.RED,
                            tooltip=f"Gastos: ${float(dato['gastos']):,.2f}",
                            border_radius=0,
                        ),
                    ],
                ),
            )
    
    bar_chart = ft.BarChart(
        bar_groups=bar_chart_data if bar_chart_data else [
            ft.BarChartGroup(x=0, bar_rods=[])
        ],
        border=ft.border.all(1, ft.Colors.GREY_400),
        left_axis=ft.ChartAxis(
            labels_size=40,
        ),
        bottom_axis=ft.ChartAxis(
            labels=[],
            labels_size=40,
        ),
        tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
        max_y=max([max(float(d['ingresos']), float(d['gastos'])) for d in datos_mensuales] + [1000]) if datos_mensuales else 1000,
        interactive=True,
        expand=True,
    )

    # Gráfico de pastel: Gastos por categoría
    gastos_categoria = db.obtener_gastos_por_categoria(mes_actual) if db else []
    pie_chart_sections = []
    colors = [ft.Colors.BLUE, ft.Colors.GREEN, ft.Colors.ORANGE, ft.Colors.PURPLE,
              ft.Colors.PINK, ft.Colors.AMBER, ft.Colors.CYAN, ft.Colors.INDIGO]
    total_gastos_cat = sum(float(g['total']) for g in gastos_categoria) if gastos_categoria else 1
    
    for i, cat in enumerate(gastos_categoria[:8]):  # Máximo 8 categorías
        porcentaje = (float(cat['total']) / total_gastos_cat * 100) if total_gastos_cat > 0 else 0
        pie_chart_sections.append(
            ft.PieChartSection(
                float(cat['total']),
                title=f"{cat['categoria'][:10]}\n{porcentaje:.1f}%",
                color=colors[i % len(colors)],
                radius=100,
            )
        )
    
    pie_chart = ft.PieChart(
        sections=pie_chart_sections if pie_chart_sections else [],
        sections_space=2,
        center_space_radius=40,
    )

    # Gráfico de línea: Tendencia de ingresos y gastos
    datos_tendencia = db.obtener_datos_mensuales(6) if db else []
    line_chart_data = []
    if datos_tendencia:
        max_val = max([max(float(d['ingresos']), float(d['gastos'])) for d in datos_tendencia] + [1000])
        # Serie de ingresos
        ingresos_points = [
            ft.LineChartDataPoint(i, float(dato['ingresos']) / max_val * 100)
            for i, dato in enumerate(datos_tendencia)
        ]
        # Serie de gastos
        gastos_points = [
            ft.LineChartDataPoint(i, float(dato['gastos']) / max_val * 100)
            for i, dato in enumerate(datos_tendencia)
        ]
        
        line_chart_data = [
            ft.LineChartData(
                data_points=ingresos_points,
                stroke_width=3,
                color=ft.Colors.GREEN,
                curved=True,
            ),
            ft.LineChartData(
                data_points=gastos_points,
                stroke_width=3,
                color=ft.Colors.RED,
                curved=True,
            ),
        ]
    
    line_chart = ft.LineChart(
        data_series=line_chart_data if line_chart_data else [],
        border=ft.border.all(1, ft.Colors.GREY_400),
        left_axis=ft.ChartAxis(
            labels_size=40,
        ),
        bottom_axis=ft.ChartAxis(
            labels=[
                ft.ChartAxisLabel(
                    value=i,
                    label=ft.Container(
                        ft.Text(datos_tendencia[i]['mes'] if i < len(datos_tendencia) else "", size=12),
                        padding=10,
                    ),
                )
                for i in range(len(datos_tendencia))
            ] if datos_tendencia else [],
            labels_size=40,
        ),
        tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
        min_y=0,
        max_y=100,
        expand=True,
    )

    # Últimas transacciones
    table_rows = ft.Column(spacing=6)
    for t in ultimas[:8]:
        fecha = t.get("fecha")
        if isinstance(fecha, (str,)):
            fecha_text = fecha
        else:
            fecha_text = fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else str(fecha)
        row = ft.Row([
            ft.Text(fecha_text, width=110),
            colored_badge(t.get("tipo", "").capitalize(), color="#388E3C" if t.get("tipo") == "ingreso" else "#D32F2F"),
            ft.Text(f"${float(t.get('monto')):,.2f}", width=110),
            ft.Text(t.get("categoria_nombre") or "", width=160),
            ft.Text(t.get("descripcion") or "", expand=1),
        ], alignment="spaceBetween")
        table_rows.controls.append(row)
        table_rows.controls.append(ft.Divider())

    content = ft.Column([
        ft.Text("📊 Dashboard", size=30, weight="bold"),
        ft.Text("Resumen rápido de tus finanzas", size=14, color="grey"),
        ft.Divider(),
        card_row,
        ft.Divider(height=20),
        ft.Row([
            ft.Column([
                ft.Text("Ingresos vs Gastos (últimos 6 meses)", size=16, weight="bold"),
                ft.Container(content=bar_chart, height=300, padding=10)
            ], expand=1),
            ft.Column([
                ft.Text("Gastos por Categoría", size=16, weight="bold"),
                ft.Container(content=pie_chart, height=300, padding=10, alignment=ft.alignment.center)
            ], expand=1),
        ], spacing=20),
        ft.Divider(height=20),
        ft.Text("Tendencia de Ingresos y Gastos", size=16, weight="bold"),
        ft.Container(content=line_chart, height=250, padding=10),
        ft.Divider(height=20),
        ft.Text("Últimas transacciones", size=18, weight="bold"),
        table_rows
    ], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO)

    container = ft.Container(content=content, padding=20)
    return container


# ---------------------------
# CATEGORÍAS
# ---------------------------
def categorias_screen(page: ft.Page):
    # UI controls
    nombre_input = ft.TextField(label="Nombre", width=300)
    tipo_dropdown = ft.Dropdown(
        label="Tipo",
        width=300,
        options=[
            ft.dropdown.Option("ingreso", text="Ingreso"),
            ft.dropdown.Option("gasto", text="Gasto")
        ]
    )
    mensaje = ft.Text("", color="green")

    # Tabla (Column) dinámica
    tabla = ft.Column()

    def actualizar_tabla():
        tabla.controls.clear()
        cats = categoria_model.obtener_todas() or []
        for c in cats:
            cat_id = c["id"]  # Capturar el ID fuera del lambda
            row = ft.Row([
                ft.Text(c["nombre"], width=240),
                ft.Text(c["tipo"].capitalize(), width=100),
                ft.ElevatedButton("Eliminar", on_click=lambda e, id=cat_id: confirm_delete(id), bgcolor="#D32F2F", color="white")
            ], alignment="spaceBetween")
            tabla.controls.append(row)
            tabla.controls.append(ft.Divider())
        page.update()

    # Actions
    def crear_categoria(e):
        nombre = nombre_input.value or ""
        tipo = tipo_dropdown.value or ""
        ok, res = categoria_model.crear_categoria(nombre, tipo)
        if ok:
            simple_toast(page, "Categoría creada correctamente.")
            nombre_input.value = ""
            tipo_dropdown.value = None
        else:
            simple_toast(page, f"Error: {res}", color="#D32F2F")
        actualizar_tabla()

    def confirm_delete(id):
        def ejecutar_eliminacion(e):
            do_delete(id)
        
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar categoría"),
            content=ft.Text("¿Seguro quieres eliminar esta categoría?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dlg, 'open', False) or page.update()),
                ft.ElevatedButton("Confirmar", on_click=ejecutar_eliminacion, bgcolor="#1976D2", color="white")
            ],
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def do_delete(id):
        print(f"Intentando eliminar categoría con ID: {id}")  # Debug
        resultado = categoria_model.eliminar_categoria(id)
        print(f"Resultado de eliminación: {resultado}")  # Debug
        if resultado:
            simple_toast(page, "Categoría eliminada.", color="#1976D2")
            # Cerrar el diálogo
            if page.dialog:
                page.dialog.open = False
        else:
            simple_toast(page, "Error al eliminar la categoría.", color="#D32F2F")
        actualizar_tabla()
        page.update()


    # Inicializar tabla y layout
    actualizar_tabla()

    layout = ft.Column(
        [
            ft.Text("📁 Gestión de categorías", size=28, weight="bold"),
            ft.Row([
                ft.Column([nombre_input, tipo_dropdown, ft.Row([ft.ElevatedButton("Crear", on_click=crear_categoria)])]),
                ft.Column([tabla], expand=True)
            ], alignment="spaceBetween", spacing=30)
        ],
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO
    )

    return ft.Container(content=layout, padding=20)


# ---------------------------
# TRANSACCIONES
# ---------------------------
def transacciones_screen(page: ft.Page):
    # Función para inicializar categorías por defecto
    def inicializar_categorias_default():
        cats = categoria_model.obtener_todas() or []
        if len(cats) == 0:
            # Crear categorías por defecto
            categorias_default = [
                ("Alimentación", "gasto"),
                ("Transporte", "gasto"),
                ("Servicios", "gasto"),
                ("Entretenimiento", "gasto"),
                ("Salud", "gasto"),
                ("Educación", "gasto"),
                ("Ropa", "gasto"),
                ("Otros Gastos", "gasto"),
                ("Salario", "ingreso"),
                ("Freelance", "ingreso"),
                ("Inversiones", "ingreso"),
                ("Regalos", "ingreso"),
                ("Otros Ingresos", "ingreso"),
            ]
            for nombre, tipo in categorias_default:
                ok, res = categoria_model.crear_categoria(nombre, tipo)
                if not ok:
                    # Si falla, continuar con las demás
                    continue
            simple_toast(page, "Categorías por defecto creadas", color="#388E3C")
    
    # Inicializar categorías si no hay ninguna
    inicializar_categorias_default()
    
    # Controls
    tipo_dropdown = ft.Dropdown(
        label="Tipo", 
        width=200, 
        value="gasto", 
        options=[
            ft.dropdown.Option("ingreso", text="Ingreso"),
            ft.dropdown.Option("gasto", text="Gasto")
        ]
    )
    def validate_numeric_monto(e):
        value = e.control.value
        if value:
            cleaned = limpiar_texto_numerico(value)
            if cleaned != value:
                e.control.value = cleaned
                page.update()
    
    monto_input = ft.TextField(
        label="Monto", 
        width=200, 
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=validate_numeric_monto
    )
    
    # DatePicker según documentación de Flet
    fecha_picker = ft.DatePicker(
        first_date=datetime(2020, 1, 1),
        last_date=datetime(2030, 12, 31),
        on_change=lambda e: change_date(e)
    )
    page.overlay.append(fecha_picker)
    
    fecha_input = ft.TextField(
        label="Fecha", 
        width=200, 
        value=datetime.now().strftime("%Y-%m-%d"),
        read_only=True,
        suffix_icon=ft.Icons.CALENDAR_MONTH
    )
    
    def change_date(e):
        if fecha_picker.value:
            fecha_str = fecha_picker.value.strftime("%Y-%m-%d")
            fecha_input.value = fecha_str
            page.update()
    
    def open_date_picker(e):
        page.open(fecha_picker)
    
    fecha_button = ft.ElevatedButton(
        "Seleccionar fecha",
        icon=ft.Icons.CALENDAR_MONTH,
        on_click=open_date_picker
    )
    
    fecha_row = ft.Row([fecha_input, fecha_button], spacing=10)
    
    descripcion_input = ft.TextField(label="Descripción", width=400)
    fuente_input = ft.TextField(label="Fuente", width=200)

    # Función para actualizar categorías según el tipo seleccionado
    def actualizar_categorias_por_tipo():
        tipo_seleccionado = tipo_dropdown.value
        if tipo_seleccionado:
            cats = categoria_model.obtener_todas() or []
            # Filtrar categorías por tipo
            cats_filtradas = [c for c in cats if c["tipo"] == tipo_seleccionado]
            cat_options = [ft.dropdown.Option(str(c["id"]), text=c["nombre"]) for c in cats_filtradas]
            categoria_dropdown.options = cat_options
            # Usar directamente el ID de la primera categoría filtrada
            categoria_dropdown.value = str(cats_filtradas[0]["id"]) if cats_filtradas else None
            page.update()
    
    # categorias para dropdown (inicialmente vacío, se actualizará cuando se seleccione el tipo)
    categoria_dropdown = ft.Dropdown(label="Categoría", width=300, options=[])
    
    # Actualizar categorías cuando cambia el tipo
    def on_tipo_change(e):
        actualizar_categorias_por_tipo()
    
    tipo_dropdown.on_change = on_tipo_change
    
    # Inicializar categorías al cargar
    actualizar_categorias_por_tipo()

    # Variables para ordenamiento
    transacciones_todas = []
    columna_orden = "tipo"
    orden_ascendente = False
    
    def obtener_transacciones():
        nonlocal transacciones_todas
        transacciones_todas = transaccion_model.obtener_todas() or []
        for t in transacciones_todas:
            fecha = t.get("fecha")
            fecha_text = fecha if isinstance(fecha, str) else (fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else str(fecha))
            t["fecha_text"] = fecha_text
            t["cat_name"] = t.get("categoria_nombre") or ""
        ordenar_tabla()
        actualizar_datatable()
    
    def ordenar_por_columna(columna):
        nonlocal columna_orden, orden_ascendente
        if columna_orden == columna:
            orden_ascendente = not orden_ascendente
        else:
            columna_orden = columna
            orden_ascendente = True
        ordenar_tabla()
        actualizar_datatable()
    
    def ordenar_tabla():
        nonlocal transacciones_todas, columna_orden, orden_ascendente
        reverse = not orden_ascendente
        if columna_orden == "monto":
            transacciones_todas.sort(key=lambda x: float(x.get("monto", 0)), reverse=reverse)
        elif columna_orden == "categoria":
            transacciones_todas.sort(key=lambda x: x.get("cat_name", ""), reverse=reverse)
        elif columna_orden == "tipo":
            transacciones_todas.sort(key=lambda x: x.get("tipo", ""), reverse=reverse)
    
    def actualizar_datatable():
        data_table.rows.clear()
        for t in transacciones_todas:
            trans_id = t["id"]  # Capturar el ID fuera del lambda
            tipo_text = t.get("tipo", "").capitalize()
            color_tipo = ft.Colors.GREEN if t.get("tipo") == "ingreso" else ft.Colors.RED
            data_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(tipo_text, size=12, color="white"),
                                padding=ft.padding.symmetric(horizontal=8, vertical=4),
                                bgcolor=color_tipo,
                                border_radius=20
                            )
                        ),
                        ft.DataCell(ft.Text(f"${float(t.get('monto')):,.2f}")),
                        ft.DataCell(ft.Text(t.get("cat_name", ""))),
                        ft.DataCell(ft.Text(t.get("descripcion") or "")),
                        ft.DataCell(
                            ft.IconButton(icon=ft.Icons.DELETE, on_click=lambda e, id=trans_id: confirm_delete_transaccion(id), tooltip="Eliminar", icon_color=ft.Colors.RED)
                        ),
                    ],
                )
            )
        page.update()
    
    def exportar_excel():
        exito, filename, mensaje = exportar_transacciones_excel(transacciones_todas)
        if exito:
            simple_toast(page, mensaje or f"Excel exportado: {filename}", color="#388E3C")
            abrir_archivo(filename)
        else:
            simple_toast(page, f"Error: {mensaje}", color="#D32F2F")
    
    def exportar_pdf():
        exito, filename, mensaje = exportar_transacciones_pdf(transacciones_todas)
        if exito:
            simple_toast(page, f"PDF exportado: {filename}", color="#388E3C")
            abrir_archivo(filename)
        else:
            simple_toast(page, f"Error: {mensaje}", color="#D32F2F")
    
    data_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Tipo"), on_sort=lambda e: ordenar_por_columna("tipo")),
            ft.DataColumn(ft.Text("Monto"), on_sort=lambda e: ordenar_por_columna("monto")),
            ft.DataColumn(ft.Text("Categoría"), on_sort=lambda e: ordenar_por_columna("categoria")),
            ft.DataColumn(ft.Text("Descripción")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[],
        sort_column_index=0,
        sort_ascending=False,
    )
    
    def actualizar_tabla():
        obtener_transacciones()

    def crear_transaccion(e):
        # validations
        es_valido, monto, mensaje_error = validar_monto(monto_input.value)
        if not es_valido:
            simple_toast(page, mensaje_error or "Monto inválido", color="#D32F2F")
            return

        fecha = fecha_input.value
        tipo = tipo_dropdown.value
        descripcion = descripcion_input.value or ""
        fuente = fuente_input.value or ""
        categoria_id = int(categoria_dropdown.value) if categoria_dropdown.value else None

        if not categoria_id:
            simple_toast(page, "Por favor selecciona una categoría", color="#D32F2F")
            return

        ok, msg = transaccion_model.crear(tipo, monto, fecha, descripcion, fuente, categoria_id)
        if ok:
            simple_toast(page, "Transacción registrada")
            monto_input.value = ""
            descripcion_input.value = ""
            fuente_input.value = ""
            fecha_input.value = datetime.now().strftime("%Y-%m-%d")
            actualizar_tabla()
        else:
            simple_toast(page, f"Error: {msg}", color="#D32F2F")

    def confirm_delete_transaccion(id):
        def ejecutar_eliminacion(e):
            do_delete_transaccion(id)
        
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar transacción"),
            content=ft.Text("¿Seguro quieres eliminar esta transacción?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dlg, 'open', False) or page.update()),
                ft.ElevatedButton("Confirmar", on_click=ejecutar_eliminacion, bgcolor="#1976D2", color="white")
            ],
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def do_delete_transaccion(id):
        print(f"Intentando eliminar transacción con ID: {id}")  # Debug
        resultado = transaccion_model.eliminar(id)
        print(f"Resultado de eliminación: {resultado}")  # Debug
        if resultado:
            simple_toast(page, "Transacción eliminada", color="#1976D2")
            # Cerrar el diálogo
            if page.dialog:
                page.dialog.open = False
        else:
            simple_toast(page, "Error al eliminar la transacción", color="#D32F2F")
        actualizar_tabla()
        page.update()

    # layout
    form = ft.Column([
        ft.Row([tipo_dropdown, monto_input, fecha_row], spacing=12),
        ft.Row([categoria_dropdown, fuente_input, descripcion_input], spacing=12),
        ft.Row([ft.ElevatedButton("Registrar", on_click=crear_transaccion)], alignment="start")
    ], spacing=12)

    actualizar_tabla()
    layout = ft.Column([
        ft.Row([
            ft.Text("💸 Transacciones", size=28, weight="bold"),
            ft.Row([
                ft.ElevatedButton("📥 Exportar Excel", icon=ft.Icons.DOWNLOAD, on_click=lambda e: exportar_excel()),
                ft.ElevatedButton("📄 Exportar PDF", icon=ft.Icons.PICTURE_AS_PDF, on_click=lambda e: exportar_pdf()),
                ft.IconButton(icon=ft.Icons.REFRESH, tooltip="Actualizar", on_click=lambda e: actualizar_tabla())
            ], spacing=10)
        ], alignment="spaceBetween"),
        ft.Divider(),
        form,
        ft.Divider(),
        ft.Text("Historial de transacciones", size=18, weight="bold"),
        ft.Container(
            content=ft.Column([data_table], scroll=ft.ScrollMode.AUTO),
            height=400,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=8,
            padding=10
        )
    ], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO)

    return ft.Container(content=layout, padding=20)


# ---------------------------
# PRESUPUESTOS
# ---------------------------
def presupuestos_screen(page: ft.Page):
    # Inputs
    cats = categoria_model.obtener_todas() or []
    cat_opts = [ft.dropdown.Option(str(c["id"]), text=c["nombre"]) for c in cats]
    categoria_dropdown = ft.Dropdown(label="Categoría", options=cat_opts, width=300, value=str(cats[0]["id"]) if cats else None)
    def validate_numeric_limite(e):
        value = e.control.value
        if value:
            cleaned = limpiar_texto_numerico(value)
            if cleaned != value:
                e.control.value = cleaned
                page.update()
    
    limite_input = ft.TextField(
        label="Límite (ej: 450000)", 
        width=200,
        keyboard_type=ft.KeyboardType.NUMBER,
        on_change=validate_numeric_limite
    )
    
    # DatePicker según documentación de Flet (igual que en transacciones)
    fecha_picker = ft.DatePicker(
        first_date=datetime(2020, 1, 1),
        last_date=datetime(2030, 12, 31),
        on_change=lambda e: change_date(e)
    )
    page.overlay.append(fecha_picker)
    
    fecha_input = ft.TextField(
        label="Fecha", 
        width=200, 
        value=datetime.now().strftime("%Y-%m-%d"),
        read_only=True,
        suffix_icon=ft.Icons.CALENDAR_MONTH
    )
    
    def change_date(e):
        if fecha_picker.value:
            fecha_str = fecha_picker.value.strftime("%Y-%m-%d")
            fecha_input.value = fecha_str
            page.update()
    
    def open_date_picker(e):
        page.open(fecha_picker)
    
    fecha_button = ft.ElevatedButton(
        "Seleccionar fecha",
        icon=ft.Icons.CALENDAR_MONTH,
        on_click=open_date_picker
    )
    
    fecha_row = ft.Row([fecha_input, fecha_button], spacing=10)

    tabla = ft.Column()

    def actualizar_tabla():
        tabla.controls.clear()
        presupuestos = presupuesto_model.obtener_todos() or []
        for p in presupuestos:
            pres_id = p["id"]  # Capturar el ID fuera del lambda
            
            # Mostrar la fecha guardada tal como está (puede ser YYYY-MM-DD o YYYY-MM)
            mes_año = p.get("mes_año", "")
            # Si es formato YYYY-MM (7 caracteres), convertir a YYYY-MM-DD para mostrar
            if mes_año and len(mes_año) == 7:
                fecha_completa = f"{mes_año}-01"  # Para presupuestos antiguos con solo mes
            elif mes_año and len(mes_año) == 10:
                fecha_completa = mes_año  # Ya tiene formato completo YYYY-MM-DD, mostrarlo tal cual
            else:
                fecha_completa = mes_año if mes_año else ""
            
            row = ft.Row([
                ft.Text(p["categoria_nombre"], width=240),
                ft.Text(fecha_completa, width=120),
                ft.Text(f"${float(p['limite']):,.2f}", width=160),
                ft.ElevatedButton("Eliminar", on_click=lambda e, id=pres_id: confirm_delete_presupuesto(id), bgcolor="#D32F2F", color="white")
            ], alignment="spaceBetween")
            tabla.controls.append(row)
            tabla.controls.append(ft.Divider())
        page.update()

    def crear_presupuesto(e):
        es_valido, limite, mensaje_error = validar_limite_presupuesto(limite_input.value)
        if not es_valido:
            simple_toast(page, mensaje_error or "Límite inválido", color="#D32F2F")
            return
        categoria_id = int(categoria_dropdown.value) if categoria_dropdown.value else None
        # Guardar la fecha completa que el usuario seleccionó (YYYY-MM-DD)
        fecha_completa = fecha_input.value
        if not fecha_completa or len(fecha_completa) < 10:
            fecha_completa = datetime.now().strftime("%Y-%m-%d")
        # Guardar la fecha completa tal como la seleccionó el usuario
        ok, res = presupuesto_model.crear(categoria_id, limite, fecha_completa)
        if ok:
            simple_toast(page, "Presupuesto creado")
            limite_input.value = ""
            fecha_input.value = datetime.now().strftime("%Y-%m-%d")
            actualizar_tabla()
        else:
            simple_toast(page, f"Error: {res}", color="#D32F2F")

    def confirm_delete_presupuesto(id):
        def ejecutar_eliminacion(e):
            do_delete_presupuesto(id)
        
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Eliminar presupuesto"),
            content=ft.Text("¿Seguro quieres eliminar este presupuesto?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dlg, 'open', False) or page.update()),
                ft.ElevatedButton("Confirmar", on_click=ejecutar_eliminacion, bgcolor="#1976D2", color="white")
            ],
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def do_delete_presupuesto(id):
        print(f"Intentando eliminar presupuesto con ID: {id}")  # Debug
        resultado = presupuesto_model.eliminar(id)
        print(f"Resultado de eliminación: {resultado}")  # Debug
        if resultado:
            simple_toast(page, "Presupuesto eliminado", color="#1976D2")
            # Cerrar el diálogo
            if page.dialog:
                page.dialog.open = False
        else:
            simple_toast(page, "Error al eliminar el presupuesto", color="#D32F2F")
        actualizar_tabla()
        page.update()

    actualizar_tabla()

    layout = ft.Column([
        ft.Text("📅 Presupuestos", size=28, weight="bold"),
        ft.Divider(),
        ft.Row([categoria_dropdown, limite_input, fecha_row, ft.ElevatedButton("Crear", on_click=crear_presupuesto)], spacing=12),
        ft.Divider(),
        ft.Text("Presupuestos guardados", size=18, weight="bold"),
        tabla
    ], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO)

    return ft.Container(content=layout, padding=20)


# ---------------------------
# ALERTAS
# ---------------------------
def alertas_screen(page: ft.Page):
    tabla = ft.Column()

    def actualizar_tabla():
        tabla.controls.clear()
        alertas = alerta_model.obtener_todas() or []
        
        if not alertas:
            tabla.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.NOTIFICATIONS_NONE, size=64, color="grey"),
                        ft.Text("No hay alertas", size=18, weight="bold", color="grey"),
                        ft.Text("Las alertas aparecerán aquí cuando te acerques o superes tus presupuestos", size=14, color="grey", text_align="center")
                    ], horizontal_alignment="center", spacing=12),
                    padding=40,
                    alignment=ft.alignment.center
                )
            )
        else:
            # Separar alertas vistas y no vistas
            alertas_no_vistas = [a for a in alertas if not a.get("vista", False)]
            alertas_vistas = [a for a in alertas if a.get("vista", False)]
            
            if alertas_no_vistas:
                tabla.controls.append(ft.Text("🔔 Alertas activas", size=18, weight="bold", color="#D32F2F"))
                tabla.controls.append(ft.Divider())
                
                for a in alertas_no_vistas:
                    color_bg = "#FFF3E0" if a.get("tipo") == "advertencia" else "#FFEBEE"
                    color_border = "#F9A825" if a.get("tipo") == "advertencia" else "#D32F2F"
                    icon = ft.Icons.WARNING if a.get("tipo") == "advertencia" else ft.Icons.ERROR
                    
                    fecha = a.get("fecha")
                    if isinstance(fecha, str):
                        fecha_text = fecha
                    else:
                        fecha_text = fecha.strftime("%Y-%m-%d %H:%M") if hasattr(fecha, "strftime") else str(fecha)
                    
                    row = ft.Container(
                        content=ft.Row([
                            ft.Icon(icon, color=color_border, size=32),
                            ft.Column([
                                ft.Row([
                                    ft.Text(a.get("categoria_nombre") or "", weight="bold", size=16),
                                    ft.Text(fecha_text, size=11, color="grey")
                                ], alignment="spaceBetween"),
                                ft.Text(a.get("mensaje") or "", size=14)
                            ], expand=1, spacing=4),
                            ft.Row([
                                ft.ElevatedButton("Marcar vista", icon=ft.Icons.CHECK, on_click=lambda e, id=a["id"]: marcar_vista(id)),
                                ft.ElevatedButton("Eliminar", icon=ft.Icons.DELETE, on_click=lambda e, id=a["id"]: eliminar(id), bgcolor="#D32F2F", color="white")
                            ], spacing=8)
                        ], alignment="spaceBetween", vertical_alignment="start"),
                        padding=16,
                        bgcolor=color_bg,
                        border=ft.border.all(2, color_border),
                        border_radius=8,
                        margin=ft.margin.only(bottom=12)
                    )
                    tabla.controls.append(row)
            
            if alertas_vistas:
                if alertas_no_vistas:
                    tabla.controls.append(ft.Divider(height=20))
                tabla.controls.append(ft.Text("✓ Alertas vistas", size=18, weight="bold", color="grey"))
                tabla.controls.append(ft.Divider())
                
                for a in alertas_vistas:
                    fecha = a.get("fecha")
                    if isinstance(fecha, str):
                        fecha_text = fecha
                    else:
                        fecha_text = fecha.strftime("%Y-%m-%d %H:%M") if hasattr(fecha, "strftime") else str(fecha)
                    
                    row = ft.Row([
                        ft.Icon(ft.Icons.CHECK_CIRCLE, color="grey", size=24),
                        ft.Column([
                            ft.Row([
                                ft.Text(a.get("categoria_nombre") or "", weight="bold", size=14),
                                ft.Text(fecha_text, size=11, color="grey")
                            ], alignment="spaceBetween"),
                            ft.Text(a.get("mensaje") or "", size=13, color="grey")
                        ], expand=1, spacing=4),
                        ft.ElevatedButton("Eliminar", icon=ft.Icons.DELETE, on_click=lambda e, id=a["id"]: eliminar(id), bgcolor="#D32F2F", color="white")
                    ], alignment="spaceBetween", vertical_alignment="start")
                    tabla.controls.append(row)
                    tabla.controls.append(ft.Divider())
        
        page.update()

    def marcar_vista(id):
        alerta_model.marcar_vista(id)
        simple_toast(page, "Alerta marcada como vista", color="#388E3C")
        actualizar_tabla()

    def eliminar(id):
        confirm_dialog(page, "Eliminar alerta", "¿Seguro que quieres eliminar esta alerta?", lambda: do_eliminar(id))

    def do_eliminar(id):
        alerta_model.eliminar(id)
        simple_toast(page, "Alerta eliminada", color="#1976D2")
        actualizar_tabla()

    actualizar_tabla()

    layout = ft.Column([
        ft.Row([
            ft.Text("🔔 Alertas", size=28, weight="bold"),
            ft.IconButton(
                icon=ft.Icons.REFRESH,
                tooltip="Actualizar",
                on_click=lambda e: actualizar_tabla()
            )
        ], alignment="spaceBetween"),
        ft.Divider(),
        tabla
    ], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO)

    return ft.Container(content=layout, padding=20)
