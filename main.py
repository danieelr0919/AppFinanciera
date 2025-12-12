import flet as ft
from ui.screens import (
    dashboard_screen,
    transacciones_screen,
    categorias_screen,
    presupuestos_screen,
    alertas_screen
)

def main(page: ft.Page):
    page.title = "Finanzas App"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_min_width = 900
    page.window_min_height = 600
    page.vertical_alignment = ft.MainAxisAlignment.START
    
    # Configurar temas
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.BLUE,
        use_material3=True,
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=ft.Colors.BLUE,
        use_material3=True,
    )

    # Estado global de navegación
    current_screen = ft.Column(expand=True)
    current_screen_name = "dashboard"  # Guardar el nombre de la pantalla actual
    
    # Diccionario de navegación
    routes = {
        "dashboard": dashboard_screen,
        "transacciones": transacciones_screen,
        "categorias": categorias_screen,
        "presupuestos": presupuestos_screen,
        "alertas": alertas_screen
    }

    # Función para cambiar de pantalla
    def navegar(screen_name):
        global current_screen_name
        current_screen_name = screen_name
        current_screen.controls.clear()
        current_screen.controls.append(routes[screen_name](page))
        current_screen.update()
    
    # Función para cambiar tema
    def toggle_theme(e):
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        # Actualizar texto e icono del botón
        if page.theme_mode == ft.ThemeMode.DARK:
            theme_button.icon = ft.Icons.LIGHT_MODE
            theme_button.text = "Modo Claro"
        else:
            theme_button.icon = ft.Icons.DARK_MODE
            theme_button.text = "Modo Oscuro"
        # Recargar la pantalla actual para aplicar el nuevo tema
        navegar(current_screen_name)
        page.update()

    # Botón de tema
    theme_button = ft.ElevatedButton(
        icon=ft.Icons.DARK_MODE,
        text="Modo Oscuro",
        on_click=toggle_theme,
        tooltip="Cambiar tema",
        height=40,
    )
    
    # Sidebar
    sidebar = ft.Container(
        width=220,
        padding=15,
        content=ft.Column(
            controls=[
                ft.Text("💰 Finanzas App", size=22, weight="bold"),
                theme_button,
                ft.Divider(),

                ft.ListTile(
                    title=ft.Text("📊 Dashboard"),
                    leading=ft.Icon(ft.Icons.HOME),
                    on_click=lambda _: navegar("dashboard")
                ),
                ft.ListTile(
                    title=ft.Text("💸 Transacciones"),
                    leading=ft.Icon(ft.Icons.SWAP_VERT),
                    on_click=lambda _: navegar("transacciones")
                ),
                ft.ListTile(
                    title=ft.Text("📁 Categorías"),
                    leading=ft.Icon(ft.Icons.CATEGORY),
                    on_click=lambda _: navegar("categorias")
                ),
                ft.ListTile(
                    title=ft.Text("📅 Presupuestos"),
                    leading=ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET),
                    on_click=lambda _: navegar("presupuestos")
                ),
                ft.ListTile(
                    title=ft.Text("🔔 Alertas"),
                    leading=ft.Icon(ft.Icons.NOTIFICATIONS),
                    on_click=lambda _: navegar("alertas")
                ),
            ]
        )
    )

    # Layout principal
    layout = ft.Row(
        controls=[
            sidebar,
            current_screen
        ],
        expand=True
    )

    page.add(layout)

    # Cargar pantalla inicial
    navegar("dashboard")


ft.app(target=main)
