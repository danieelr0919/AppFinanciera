"""
Módulo de generación de reportes y exportación de datos
"""
from datetime import datetime
import os
import platform


def exportar_transacciones_excel(transacciones, filename=None):
    """
    Exporta transacciones a formato Excel (.xlsx) o CSV
    
    Args:
        transacciones: Lista de diccionarios con las transacciones
        filename: Nombre del archivo (opcional, se genera automáticamente si no se proporciona)
    
    Returns:
        tuple: (exito: bool, filename: str, mensaje_error: str)
    """
    try:
        # Intentar usar openpyxl para Excel real
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            
            if not filename:
                filename = f"transacciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Transacciones"
            
            # Encabezados
            headers = ['Fecha', 'Tipo', 'Monto', 'Categoría', 'Descripción', 'Fuente']
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")
            
            # Datos
            for row_num, t in enumerate(transacciones, 2):
                fecha = t.get("fecha") or t.get("fecha_text", "")
                if isinstance(fecha, str):
                    fecha_text = fecha
                else:
                    fecha_text = fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else str(fecha)
                
                ws.cell(row=row_num, column=1, value=fecha_text)
                ws.cell(row=row_num, column=2, value=t.get("tipo", "").capitalize())
                ws.cell(row=row_num, column=3, value=float(t.get("monto", 0)))
                ws.cell(row=row_num, column=4, value=t.get("categoria_nombre") or t.get("cat_name", ""))
                ws.cell(row=row_num, column=5, value=t.get("descripcion", ""))
                ws.cell(row=row_num, column=6, value=t.get("fuente", ""))
            
            # Ajustar ancho de columnas
            ws.column_dimensions['A'].width = 12
            ws.column_dimensions['B'].width = 10
            ws.column_dimensions['C'].width = 15
            ws.column_dimensions['D'].width = 20
            ws.column_dimensions['E'].width = 30
            ws.column_dimensions['F'].width = 20
            
            wb.save(filename)
            return True, filename, None
            
        except ImportError:
            # Si openpyxl no está instalado, usar CSV
            import csv
            
            if not filename:
                filename = f"transacciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['Fecha', 'Tipo', 'Monto', 'Categoría', 'Descripción', 'Fuente'])
                for t in transacciones:
                    fecha = t.get("fecha") or t.get("fecha_text", "")
                    if isinstance(fecha, str):
                        fecha_text = fecha
                    else:
                        fecha_text = fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else str(fecha)
                    
                    writer.writerow([
                        fecha_text,
                        t.get("tipo", "").capitalize(),
                        f"{float(t.get('monto', 0)):,.2f}",
                        t.get("categoria_nombre") or t.get("cat_name", ""),
                        t.get("descripcion", ""),
                        t.get("fuente", "")
                    ])
            
            return True, filename, "CSV exportado (instala openpyxl para Excel: pip install openpyxl)"
            
    except Exception as e:
        return False, None, f"Error al exportar: {str(e)}"


def exportar_transacciones_pdf(transacciones, filename=None):
    """
    Exporta transacciones a formato PDF
    
    Args:
        transacciones: Lista de diccionarios con las transacciones
        filename: Nombre del archivo (opcional, se genera automáticamente si no se proporciona)
    
    Returns:
        tuple: (exito: bool, filename: str, mensaje_error: str)
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        
        if not filename:
            filename = f"transacciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title = Paragraph("Historial de Transacciones", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # Preparar datos de la tabla
        data = [['Fecha', 'Tipo', 'Monto', 'Categoría', 'Descripción', 'Fuente']]
        for t in transacciones:
            fecha = t.get("fecha") or t.get("fecha_text", "")
            if isinstance(fecha, str):
                fecha_text = fecha
            else:
                fecha_text = fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else str(fecha)
            
            data.append([
                fecha_text,
                t.get("tipo", "").capitalize(),
                f"${float(t.get('monto', 0)):,.2f}",
                t.get("categoria_nombre") or t.get("cat_name", ""),
                t.get("descripcion", "")[:30],
                t.get("fuente", "")[:20]
            ])
        
        # Crear tabla
        table = Table(data, colWidths=[1*inch, 0.8*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        
        elements.append(table)
        doc.build(elements)
        
        return True, filename, None
        
    except ImportError:
        return False, None, "Error: reportlab no está instalado. Instala con: pip install reportlab"
    except Exception as e:
        return False, None, f"Error al exportar PDF: {str(e)}"


def abrir_archivo(filename):
    """
    Abre un archivo en el sistema operativo
    
    Args:
        filename: Ruta del archivo a abrir
    """
    try:
        if platform.system() == 'Windows':
            os.startfile(filename)
        elif platform.system() == 'Darwin':  # macOS
            os.system(f'open "{filename}"')
        else:  # Linux
            os.system(f'xdg-open "{filename}"')
    except Exception as e:
        print(f"Error al abrir el archivo: {e}")


def generar_reporte_resumen(ingresos, gastos, saldo, periodo="mes actual"):
    """
    Genera un reporte de resumen financiero
    
    Args:
        ingresos: Total de ingresos
        gastos: Total de gastos
        saldo: Saldo actual
        periodo: Período del reporte
    
    Returns:
        dict: Diccionario con el resumen
    """
    return {
        "periodo": periodo,
        "ingresos": float(ingresos),
        "gastos": float(gastos),
        "saldo": float(saldo),
        "diferencia": float(ingresos) - float(gastos),
        "fecha_generacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

