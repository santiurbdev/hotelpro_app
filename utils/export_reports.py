import os
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image


def generar_pdf_factura(nombre_archivo: str, db, id_factura: int):
    # 1. Obtener datos del maestro (filtrado por ID)
    ok, facturas = db.call_procedure("sp_GetFacturasPorFecha", (None, None))
    if not ok:
        raise Exception(f"Error al consultar facturas: {facturas}")

    maestro = None
    for fila in facturas:
        if int(fila[0]) == int(id_factura):
            maestro = fila
            break

    if not maestro:
        raise Exception(f"No se encontró la factura con ID {id_factura}")

    # 2. Obtener el detalle
    ok, detalles = db.call_procedure("sp_GetDetalleFactura", (id_factura,))
    if not ok:
        raise Exception(f"Error al consultar detalle: {detalles}")

    # 3. Obtener nombres de cliente, habitación y empleado
    nombre_cliente = f"ID {maestro[2]}"
    ok_cli, cliente_data = db.call_procedure("sp_GetClienteById", (maestro[2],))
    if ok_cli and cliente_data:
        nombre_cliente = f"{cliente_data[0][1]} {cliente_data[0][2]}"

    numero_habitacion = f"ID {maestro[3]}"
    ok_hab, hab_data = db.call_procedure("sp_GetHabitacionById", (maestro[3],))
    if ok_hab and hab_data:
        numero_habitacion = hab_data[0][1]

    nombre_empleado = f"ID {maestro[4]}"
    ok_emp, emp_data = db.call_procedure("sp_GetEmpleadoById", (maestro[4],))
    if ok_emp and emp_data:
        nombre_empleado = f"{emp_data[0][1]} {emp_data[0][2]}"

    # 4. Construir el PDF
    doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
    elementos = []
    estilos = getSampleStyleSheet()

    # Logo
    logo_path = os.path.join("assets", "images", "hotelpro.ico")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=80, height=80)
        elementos.append(logo)
        elementos.append(Spacer(1, 10))

    titulo = Paragraph("<b>HotelPro - Factura de Consumo</b>", estilos["Title"])
    elementos.append(titulo)
    elementos.append(Spacer(1, 12))

    texto_maestro = f"""
    <b>Factura N°:</b> {maestro[0]}<br/>
    <b>Fecha:</b> {maestro[1]}<br/>
    <b>Cliente:</b> {nombre_cliente}<br/>
    <b>Habitación:</b> {numero_habitacion}<br/>
    <b>Empleado:</b> {nombre_empleado}<br/>
    <b>Observaciones:</b> {maestro[5] or 'N/A'}
    """
    elementos.append(Paragraph(texto_maestro, estilos["Normal"]))
    elementos.append(Spacer(1, 20))

    data = [["Servicio", "Cantidad", "Precio Unit.", "Subtotal"]]
    for det in detalles:
        data.append([
            det[4],
            str(det[1]),
            f"${float(det[2]):,.2f}",
            f"${float(det[3]):,.2f}",
        ])

    data.append(["", "", "Subtotal:", f"${float(maestro[6]):,.2f}"])
    data.append(["", "", "Impuesto:", f"${float(maestro[7]):,.2f}"])
    data.append(["", "", "TOTAL:", f"${float(maestro[8]):,.2f}"])

    tabla = Table(data, colWidths=[200, 60, 100, 100])
    estilo_tabla = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTNAME", (2, -3), (-1, -1), "Helvetica-Bold"),
    ])
    tabla.setStyle(estilo_tabla)
    elementos.append(tabla)

    doc.build(elementos)


def generar_excel_consumos(nombre_archivo: str, db, fecha_inicio=None, fecha_fin=None):
    """Genera un Excel con el listado de facturas (opcionalmente filtrado por fechas)."""
    ok, facturas = db.call_procedure("sp_GetFacturasPorFecha", (fecha_inicio, fecha_fin))
    if not ok:
        raise Exception(f"Error al consultar facturas: {facturas}")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reporte de Consumos"

    encabezados = ["ID Factura", "Fecha", "Cliente ID", "Habitación ID",
                   "Empleado ID", "Observaciones", "Subtotal", "Impuesto", "Total"]
    ws.append(encabezados)

    fill_negro = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    font_blanca = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = fill_negro
        cell.font = font_blanca
        cell.alignment = Alignment(horizontal="center")

    total_general = 0.0
    for fila in facturas:
        ws.append([fila[0], fila[1], fila[2], fila[3], fila[4],
                   fila[5] or "", fila[6], fila[7], fila[8]])
        total_general += float(fila[8])

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=7, max_col=9):
        for cell in row:
            cell.number_format = '"$"#,##0.00'

    ws.append(["", "", "", "", "", "", "", "TOTAL GENERAL:", total_general])
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True)
    ws.cell(row=ws.max_row, column=9).number_format = '"$"#,##0.00'

    # Ajustar el ancho de las columnas
    for col in ws.columns:
        max_len = max((len(str(c.value)) for c in col if c.value is not None), default=10)
        ws.column_dimensions[col[0].column_letter].width = max(max_len + 2, 20)

    wb.save(nombre_archivo)