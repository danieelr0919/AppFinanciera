import flet as ft

# Reutilizables visuales y auxiliares para las pantallas

def info_card(title: str, value: str, subtitle: str = None, width=260):
    """
    Card simple con título, valor y subtítulo (para dashboard)
    """
    children = [
        ft.Text(title, size=12, color="white70"),
        ft.Text(value, size=20, weight="bold"),
    ]
    if subtitle:
        children.append(ft.Text(subtitle, size=12, color="white70"))

    return ft.Container(
        content=ft.Column(children, spacing=6),
        width=width,
        padding=16,
        bgcolor="#2b2d42",
        border_radius=8,
        shadow=ft.BoxShadow(color="#00000022", offset=ft.Offset(0, 3))
    )

def colored_badge(text: str, color: str = "#F57C00"):
    return ft.Container(
        content=ft.Text(text, size=12, color="white"),
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
        bgcolor=color,
        border_radius=20
    )

def primary_button(label: str, on_click, icon=None):
    if icon:
        return ft.ElevatedButton(label, icon=icon, on_click=on_click)
    return ft.ElevatedButton(label, on_click=on_click)

def danger_button(label: str, on_click):
    return ft.ElevatedButton(label, on_click=on_click, bgcolor="#D32F2F", color="white")

def input_row(label: str, control):
    return ft.Row([ft.Text(label, width=140), control], alignment="start")

def confirm_dialog(page: ft.Page, title: str, text: str, on_confirm):
    def close_dialog(e):
        dlg.open = False
        page.update()
    
    def confirm_and_close(e):
        on_confirm()
        dlg.open = False
        page.update()
    
    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text(title),
        content=ft.Text(text),
        actions=[
            ft.TextButton("Cancelar", on_click=close_dialog),
            ft.ElevatedButton("Confirmar", on_click=confirm_and_close, bgcolor="#1976D2", color="white")
        ],
    )
    page.dialog = dlg
    dlg.open = True
    page.update()

def simple_toast(page: ft.Page, message: str, color="green"):
    page.snack_bar = ft.SnackBar(ft.Text(message), bgcolor=color)
    page.snack_bar.open = True
    page.update()
