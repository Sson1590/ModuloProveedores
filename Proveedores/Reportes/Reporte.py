# Reporte.py

class Reporte:
    def __init__(self, conexion):
        self.db = conexion

    # Reporte 1: Órdenes de compra por proveedor
    def obtener_reporte_ordenes_por_proveedor(self):
        cursor = self.db.obtener_cursor()
        reporte = []

        try:
            # Llamamos al procedimiento almacenado
            cursor.callproc('sp_reporte_ordenes_por_proveedor')

            # Recuperamos los resultados
            for result in cursor.stored_results():
                reporte = result.fetchall()
                print(f"Reporte órdenes por proveedor (backend): {reporte}")

            return reporte

        except Exception as e:
            print(f"Error al obtener reporte órdenes por proveedor: {str(e)}")
            return []

    def obtener_reporte_compras_por_mes(self):
        cursor = self.db.obtener_cursor()
        try:
            cursor.callproc('sp_reporte_compras_por_mes')
            filas = []
            for result in cursor.stored_results():
                filas = result.fetchall()  # lista de diccionarios
            print(f"Reporte compras por mes: {filas}")
            return filas
        except Exception as e:
            print(f"Error al obtener reporte de compras por mes: {str(e)}")
            return []

    def obtener_reporte_ordenes_por_estado(self):
        cursor = self.db.obtener_cursor()
        try:
            print("Obteniendo reporte de órdenes de compra por estado...")
            cursor.callproc('sp_reporte_ordenes_por_estado')

            filas = []
            for result in cursor.stored_results():
                filas = result.fetchall()  # lista de diccionarios

            print(f"Reporte órdenes por estado: {filas}")
            return filas
        except Exception as e:
            print(f"Error al obtener reporte de órdenes por estado: {str(e)}")
            return []