class OrdenesCrud:
    def __init__(self, conexion):
        self.db = conexion

    def verificar_proveedor(self, id_proveedor):
        cursor = self.db.obtener_cursor()
        try:
            # Usa alias para que el nombre de la columna sea estable
            cursor.execute(
                "SELECT COUNT(*) AS total FROM proveedor WHERE id = %s",
                (id_proveedor,)
            )
            result = cursor.fetchone()
            print(f"Resultado de la consulta de proveedor: {result}")  # depuración

            if not result:
                print("No se obtuvo resultado de la consulta de proveedor")
                return False

            # Soportar dict o tupla
            if isinstance(result, dict):
                total = result.get('total')
                if total is None:          # por si el driver sigue usando COUNT(*)
                    total = result.get('COUNT(*)', 0)
            else:
                # result es una tupla (count,)
                total = result[0]

            print(f"Total registros proveedor con id {id_proveedor}: {total}")
            return total > 0

        except Exception as e:
            print(f"Error al verificar proveedor: {str(e)}")
            return False

    def crear_orden_compra(self, id_proveedor, fecha_compra, valor_bruto, valor_descuento, valor_impuesto, valor_neto, estado_compra, observaciones):
        try:
            # Verificar si el proveedor existe antes de crear la orden
            if not self.verificar_proveedor(id_proveedor):
                return "Proveedor no encontrado"

            cursor = self.db.obtener_cursor()
            # Crear la orden de compra llamando al procedimiento almacenado
            cursor.callproc('sp_crear_orden_compra', (
                id_proveedor, fecha_compra, valor_bruto, valor_descuento, valor_impuesto, valor_neto, estado_compra, observaciones
            ))

            self.db.connection.commit()  # Hacemos commit después de la operación
            return "Orden de compra creada exitosamente."
        except Exception as e:
            self.db.connection.rollback()  # Revertimos los cambios en caso de error
            print(f"Error al crear orden de compra: {str(e)}")
            return f"Error al crear orden de compra: {str(e)}"

    # Método para obtener la orden de compra por ID
    def obtener_orden_compra_por_id(self, id_orden_compra):
        cursor = self.db.obtener_cursor()  # Obtener el cursor de la base de datos

        try:
            print(f"Recibiendo id_orden_compra: {id_orden_compra}")  # Verificación de entrada

            # Llamamos al procedimiento almacenado 'sp_obtener_orden_compra_por_id'
            cursor.callproc('sp_obtener_orden_compra_por_id', (id_orden_compra,))

            print("Procedimiento almacenado ejecutado correctamente.")  # Confirmación de ejecución

            orden_compra = None
            # Recuperar los resultados del procedimiento almacenado
            for result in cursor.stored_results():
                orden_compra = result.fetchone()  # Obtener una sola orden de compra (un único registro)
                print(f"Orden de compra encontrada: {orden_compra}")  # Verifica qué devuelve 'orden_compra'

            # Verificar si no se encuentra la orden
            if orden_compra is None:
                print(f"No se encontró orden de compra con ID {id_orden_compra}")
                return None

            # Ya que 'orden_compra' es un diccionario, devolvemos los datos en formato adecuado
            orden_compra_dict = {
                'id': orden_compra['id'],
                'id_prvdor': orden_compra['id_prvdor'],
                'fcha_cmpra': orden_compra['fcha_cmpra'],
                'vlor_brto': orden_compra['vlor_brto'],
                'vlor_dscto': orden_compra['vlor_dscto'],
                'vlor_impsto': orden_compra['vlor_impsto'],
                'vlor_nto': orden_compra['vlor_nto'],
                'estdo_cmpra': orden_compra['estdo_cmpra'],
                'obsvciones': orden_compra['obsvciones']
            }

            return orden_compra_dict

        except Exception as e:
            # Capturar cualquier excepción y mostrar el error
            print(f"Error al obtener la orden de compra por ID: {str(e)}")
            return f"Error al obtener la orden de compra: {str(e)}"

    # Método para listar todas las órdenes de compra
    def listar_ordenes_compra(self):
        cursor = self.db.obtener_cursor()  # Obtiene el cursor de la base de datos
        ordenes_compra = []

        try:
            print("Recibiendo solicitud para listar todas las órdenes de compra")  # Depuración de entrada

            # Llamamos al procedimiento almacenado para obtener todas las órdenes de compra
            cursor.callproc('sp_listar_ordenes_compra')  # Procedimiento almacenado para listar órdenes

            print("Procedimiento almacenado ejecutado correctamente.")  # Confirmación de ejecución

            # Recuperamos los resultados del procedimiento almacenado
            for result in cursor.stored_results():
                ordenes_compra = result.fetchall()  # Obtener todas las filas de resultados
                print(f"Órdenes de compra encontradas: {ordenes_compra}")  # Verificación

            # Si no se encontraron órdenes, devolvemos una lista vacía
            if not ordenes_compra:
                print("No se encontraron órdenes de compra.")
                return []

            # Devolvemos la lista de órdenes de compra
            return ordenes_compra

        except Exception as e:
            # Capturar cualquier error y devolver el mensaje correspondiente
            print(f"Error al listar las órdenes de compra: {str(e)}")
            return f"Error al listar las órdenes de compra: {str(e)}"

    def actualizar_orden_compra(self, id, id_prvdor, fcha_cmpra, vlor_brto, vlor_dscto, vlor_impsto, vlor_nto, estdo_cmpra, obsvciones):
        cursor = self.db.obtener_cursor()
        try:
            # Llamamos al procedimiento almacenado para actualizar la orden de compra
            cursor.callproc('sp_actualizar_orden_compra', (
                id, id_prvdor, fcha_cmpra, vlor_brto, vlor_dscto, vlor_impsto, vlor_nto, estdo_cmpra, obsvciones
            ))

            self.db.connection.commit()  # Confirmamos la transacción

            # Recuperar mensaje
            for result in cursor.stored_results():
                mensaje = result.fetchone()['mensaje']

            return mensaje

        except Exception as e:
            self.db.connection.rollback()  # Si ocurre un error, revertimos los cambios
            print(f"Error al actualizar la orden de compra: {str(e)}")
            return f"Error al actualizar la orden de compra: {str(e)}"

    # Eliminar una orden de compra
    # Eliminar una orden de compra
    def eliminar_orden_compra(self, id_orden):
        try:
            cursor = self.db.obtener_cursor()

            # 1. Verificar si la orden de compra existe
            cursor.execute("SELECT id FROM orden_compra WHERE id = %s", (id_orden,))
            orden = cursor.fetchone()

            if orden is None:
                # No existe la orden con ese ID
                return f"Orden de compra con ID {id_orden} no encontrada."

            # 2. Si existe, llamamos al procedimiento almacenado para eliminarla
            cursor.callproc('sp_eliminar_orden_compra', (id_orden,))
            self.db.connection.commit()

            return "Orden de compra eliminada exitosamente."
        except Exception as e:
            self.db.connection.rollback()
            return f"Error al eliminar orden de compra: {str(e)}"

#-----------------------------------------------------------------------------------------------------------------

    # Verificar si la orden de compra existe
    def verificar_orden_compra(self, id_compra):
        cursor = self.db.obtener_cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) AS total FROM orden_compra WHERE id = %s",
                (id_compra,)
            )
            result = cursor.fetchone()
            print(f"Resultado de la consulta de orden_compra: {result}")

            if not result:
                return False

            total = 0
            if 'total' in result:
                total = result['total']
            elif 'COUNT(*)' in result:
                total = result['COUNT(*)']

            return total > 0
        except Exception as e:
            print(f"Error al verificar la orden de compra: {str(e)}")
            return False


    def crear_orden_compra_det(self, id_compra, cantidad_elemento, costo_unitario):
        try:
            print(f"Verificando orden_compra con ID: {id_compra}")
            if not self.verificar_orden_compra(id_compra):
                print(f"No se encontró orden de compra con ID {id_compra}")
                return f"Orden de compra con ID {id_compra} no encontrada"

            cursor = self.db.obtener_cursor()

            # Llamar al procedimiento almacenado con los nombres correctos
            cursor.callproc(
                'sp_crear_orden_compra_det',
                (id_compra, cantidad_elemento, costo_unitario)
            )

            self.db.connection.commit()
            print("Detalle de orden de compra creado correctamente.")
            return "Detalle de orden de compra creado exitosamente."
        except Exception as e:
            self.db.connection.rollback()
            print(f"Error al crear detalle de orden de compra: {str(e)}")
            return f"Error al crear detalle de orden de compra: {str(e)}"


    def obtener_orden_compra_det_por_id(self, id_detalle):
        cursor = self.db.obtener_cursor()

        try:
            print(f"Recibiendo id_detalle: {id_detalle}")  # Depuración

            # Llamar al procedimiento almacenado
            cursor.callproc('sp_obtener_orden_compra_det_por_id', (id_detalle,))

            detalle = None
            # Recuperar el único registro
            for result in cursor.stored_results():
                detalle = result.fetchone()
                print(f"Detalle de orden de compra encontrado: {detalle}")

            if detalle is None:
                print(f"No se encontró detalle de orden de compra con ID {id_detalle}")
                return None

            # detalle es un dict (por el cursor dictionary=True)
            detalle_dict = {
                'id': detalle['id'],
                'id_compra': detalle['id_compra'],
                'cntdad_elemnto': detalle['cntdad_elemnto'],
                'costo_untario': detalle['costo_untario']
            }

            return detalle_dict

        except Exception as e:
            print(f"Error al obtener detalle de orden de compra por ID: {str(e)}")
            return f"Error al obtener detalle de orden de compra: {str(e)}"


    def listar_ordenes_compra_det(self):
        cursor = self.db.obtener_cursor()
        detalles = []

        try:
            print("Recibiendo solicitud para listar todos los detalles de órdenes de compra")

            cursor.callproc('sp_listar_ordenes_compra_det')

            for result in cursor.stored_results():
                detalles = result.fetchall()
                print(f"Detalles de órdenes de compra encontrados: {detalles}")

            if not detalles:
                print("No se encontraron detalles de órdenes de compra.")
                return []

            # Como ya vienen como diccionarios, los devolvemos tal cual
            return detalles

        except Exception as e:
            print(f"Error al listar los detalles de órdenes de compra: {str(e)}")
            return f"Error al listar los detalles de órdenes de compra: {str(e)}"


    def actualizar_orden_compra_det(self, id_detalle, id_compra, cntdad_elemnto, costo_untario):
        cursor = self.db.obtener_cursor()
        try:
            # Llamamos al procedimiento almacenado para actualizar el detalle
            cursor.callproc('sp_actualizar_orden_compra_det', (
                id_detalle,
                id_compra,
                cntdad_elemnto,
                costo_untario
            ))

            self.db.connection.commit()

            mensaje = "Operación realizada sin mensaje"
            for result in cursor.stored_results():
                row = result.fetchone()
                if row and 'mensaje' in row:
                    mensaje = row['mensaje']

            print(f"Resultado actualización detalle: {mensaje}")
            return mensaje

        except Exception as e:
            self.db.connection.rollback()
            print(f"Error al actualizar detalle de orden de compra: {str(e)}")
            return f"Error al actualizar detalle de orden de compra: {str(e)}"

    # Eliminar un detalle de orden de compra
    def eliminar_orden_compra_det(self, id_detalle):
        try:
            cursor = self.db.obtener_cursor()

            # Verificar si el detalle existe
            cursor.execute(
                "SELECT id FROM orden_compra_det WHERE id = %s",
                (id_detalle,)
            )
            detalle = cursor.fetchone()

            if detalle is None:
                return f"Detalle de orden de compra con ID {id_detalle} no encontrado."

            # Si existe, llamamos al procedimiento almacenado para eliminarlo
            cursor.callproc('sp_eliminar_orden_compra_det', (id_detalle,))
            self.db.connection.commit()

            return "Detalle de orden de compra eliminado exitosamente."
        except Exception as e:
            self.db.connection.rollback()
            return f"Error al eliminar detalle de orden de compra: {str(e)}"

