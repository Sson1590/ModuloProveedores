# reportes/ViewReportes.py

from flask import Flask, jsonify, send_file
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import os
from datetime import datetime
from shared.MySQLConexion import MySQLConexion
from Reporte import Reporte
from flask_swagger_ui import get_swaggerui_blueprint
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

app = Flask(__name__)
BASE_DIR = os.path.dirname(__file__)

SWAGGER_URL = '/swagger'
API_URL = '/static/swagger_reportes.json'

swaggerui_reportes = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "SophyFarm - Reportes"}
)

app.register_blueprint(swaggerui_reportes, url_prefix=SWAGGER_URL)

# Config de la base de datos (igual que en tus otros microservicios)
config_db = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': 'jeisson30092006',
    'database': 'sophyfarm'
}

conexion_db = MySQLConexion(**config_db)
reporte = Reporte(conexion_db)


# ------------- 1) ENDPOINT JSON: Órdenes por proveedor -----------------

@app.route('/reportes/ordenes_por_proveedor', methods=['GET'])
def reporte_ordenes_por_proveedor():
    datos = reporte.obtener_reporte_ordenes_por_proveedor()
    print(f"Datos reporte órdenes por proveedor: {datos}")

    if datos:
        return jsonify(datos), 200
    else:
        return jsonify({"message": "No hay datos para el reporte"}), 404


# ------------- 2) ENDPOINT PDF: Órdenes por proveedor ------------------

@app.route('/reportes/ordenes_por_proveedor/pdf', methods=['GET'])
def reporte_ordenes_por_proveedor_pdf():
    datos = reporte.obtener_reporte_ordenes_por_proveedor()

    if not datos:
        return jsonify({"message": "No hay datos para el reporte"}), 404


    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    elements = []


    styles = getSampleStyleSheet()
    titulo = Paragraph(
        "<b>Reporte: Órdenes de Compra por Proveedor</b>",
        styles['Title']
    )
    elements.append(titulo)
    elements.append(Spacer(1, 12))

    tabla_data = [["Proveedor", "Total Órdenes", "Total Neto"]]

    for fila in datos:
        tabla_data.append([
            fila.get('razon_social', ''),
            str(fila.get('total_ordenes', 0)),
            str(fila.get('total_neto', 0))
        ])

    tabla = Table(tabla_data, colWidths=[220, 120, 120])


    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),  # encabezado azul
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),

        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.6, colors.gray),
    ]))

    elements.append(tabla)


    doc.build(elements)


    buffer.seek(0)


    import os
    from datetime import datetime

    carpeta_reportes = "pdfs"
    ruta_carpeta = os.path.join(os.path.dirname(__file__), carpeta_reportes)


    os.makedirs(ruta_carpeta, exist_ok=True)

    nombre_pdf = f"reporte_ordenes_por_proveedor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    ruta_pdf = os.path.join(ruta_carpeta, nombre_pdf)


    with open(ruta_pdf, "wb") as f:
        f.write(buffer.getvalue())

    print(f"PDF guardado en: {ruta_pdf}")

    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nombre_pdf,
        mimetype="application/pdf"
    )


# ------------------ 2) REPORTE JSON: Compras por mes ------------------

@app.route('/reportes/compras_por_mes', methods=['GET'])
def reporte_compras_por_mes():
    datos = reporte.obtener_reporte_compras_por_mes()
    print(f"Datos reporte compras por mes: {datos}")

    if datos:
        return jsonify(datos), 200
    else:
        return jsonify({"message": "No hay datos para el reporte"}), 404

@app.route('/reportes/compras_por_mes/pdf', methods=['GET'])
def reporte_compras_por_mes_pdf():
    datos = reporte.obtener_reporte_compras_por_mes()

    if not datos:
        return jsonify({"message": "No hay datos para el reporte"}), 404


    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    elements = []

    styles = getSampleStyleSheet()
    titulo = Paragraph(
        "<b>Reporte: Compras por mes</b>",
        styles['Title']
    )
    elements.append(titulo)
    elements.append(Spacer(1, 12))


    tabla_data = [["Periodo (Año-Mes)", "Total órdenes", "Total neto"]]

    for fila in datos:
        periodo = fila.get('periodo', '')
        total_ordenes = str(fila.get('total_ordenes', 0))
        total_neto = str(fila.get('total_neto', 0))

        tabla_data.append([periodo, total_ordenes, total_neto])

    tabla = Table(tabla_data, colWidths=[200, 150, 150])

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#43A047')),  # encabezado verde
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),

        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.6, colors.gray),
    ]))

    elements.append(tabla)


    doc.build(elements)
    buffer.seek(0)


    carpeta_reportes = "pdfs"
    ruta_carpeta = os.path.join(os.path.dirname(__file__), carpeta_reportes)
    os.makedirs(ruta_carpeta, exist_ok=True)

    nombre_pdf = f"reporte_compras_por_mes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    ruta_pdf = os.path.join(ruta_carpeta, nombre_pdf)

    with open(ruta_pdf, "wb") as f:
        f.write(buffer.getvalue())

    print(f"PDF de compras por mes guardado en: {ruta_pdf}")


    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nombre_pdf,
        mimetype="application/pdf"
    )


#Reporte ordenes por estado -----------------------------------------

@app.route('/reportes/ordenes_por_estado', methods=['GET'])
def reporte_ordenes_por_estado():
    datos = reporte.obtener_reporte_ordenes_por_estado()
    print(f"Datos reporte órdenes por estado: {datos}")

    if datos:
        return jsonify(datos), 200
    else:
        return jsonify({"message": "No hay datos para el reporte de órdenes por estado"}), 404


@app.route('/reportes/ordenes_por_estado/pdf', methods=['GET'])
def reporte_ordenes_por_estado_pdf():
    datos = reporte.obtener_reporte_ordenes_por_estado()

    if not datos:
        return jsonify({"message": "No hay datos para el reporte"}), 404


    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    elements = []

    styles = getSampleStyleSheet()
    titulo = Paragraph(
        "<b>Reporte: Órdenes de compra por estado</b>",
        styles['Title']
    )
    elements.append(titulo)
    elements.append(Spacer(1, 12))


    tabla_data = [["Estado", "Total órdenes", "Total neto"]]

    for fila in datos:
        estado = fila.get('estdo_cmpra', '')
        total_ordenes = str(fila.get('total_ordenes', 0))
        total_neto = str(fila.get('total_neto', 0))

        tabla_data.append([estado, total_ordenes, total_neto])

    tabla = Table(tabla_data, colWidths=[150, 150, 150])

    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#43A047')),  # encabezado verde
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),

        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),

        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.6, colors.gray),
    ]))

    elements.append(tabla)


    doc.build(elements)
    buffer.seek(0)


    carpeta_reportes = "pdfs"
    ruta_carpeta = os.path.join(os.path.dirname(__file__), carpeta_reportes)
    os.makedirs(ruta_carpeta, exist_ok=True)

    nombre_pdf = f"reporte_ordenes_por_estado_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    ruta_pdf = os.path.join(ruta_carpeta, nombre_pdf)

    with open(ruta_pdf, "wb") as f:
        f.write(buffer.getvalue())

    print(f"PDF de órdenes por estado guardado en: {ruta_pdf}")


    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nombre_pdf,
        mimetype="application/pdf"
    )



if __name__ == '__main__':
    app.run(port=5002, debug=True)
