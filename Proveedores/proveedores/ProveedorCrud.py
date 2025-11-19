class ProveedorCrud:
    def __init__(self, conexion):
        self.db = conexion


    # Verificar si el proveedor existe
    def verificar_proveedor(self, id):
        cursor = self.db.obtener_cursor()
        cursor.execute("SELECT COUNT(*) FROM proveedor WHERE id = %s", (id,))
        result = cursor.fetchone()
        return result[0] > 0  # Devuelve True si el proveedor existe


    # Verificar si el tipo de proveedor existe antes de insertar el proveedor
    def verificar_tipo_proveedor(self, id_tpo_proveedor):
        cursor = self.db.obtener_cursor()
        cursor.execute("SELECT COUNT(*) FROM tipo_proveedor WHERE id = %s", (id_tpo_proveedor,))
        result = cursor.fetchone()
        return result[0] > 0  # Devuelve True si el tipo de proveedor existe

#----------------------------------------------------------------------------------------------------------------
    def insertar_proveedor(self, id_tpo_proveedor, dcmnto_prvdor, razon_social, rprsntante_prvdor,
                           drccion_prvdor, correo_prvdor, telefono_prvdor, contacto_prvdor,
                           saldo_actual, compras_mes, estdo_prvdor):
        cursor = self.db.obtener_cursor()
        try:

            print(f"Ingresando proveedor con id_tpo_proveedor: {id_tpo_proveedor}, dcmnto_prvdor: {dcmnto_prvdor}, razon_social: {razon_social}")

            cursor.callproc('sp_insertar_proveedor', (
                id_tpo_proveedor, dcmnto_prvdor, razon_social, rprsntante_prvdor,
                drccion_prvdor, correo_prvdor, telefono_prvdor, contacto_prvdor,
                saldo_actual, compras_mes, estdo_prvdor
            ))
            self.db.connection.commit()  # Hacemos commit después de la operación
            return "Proveedor insertado exitosamente."
        except Exception as e:
            self.db.connection.rollback()  # Revertimos cambios en caso de error
            print(f"Error al insertar proveedor: {str(e)}")  # Mensaje de error detallado
            return f"Error al insertar proveedor: {str(e)}"


    # Listar todos los proveedores
    def listar_proveedores(self):
        cursor = self.db.obtener_cursor()  # Obtiene el cursor
        proveedores = []

        try:
            cursor.callproc('sp_listar_proveedores')  # Llamamos al procedimiento almacenado
            for result in cursor.stored_results():
                proveedores = result.fetchall()  # Obtenemos todas las filas
                print(f"Proveedores encontrados en el backend: {proveedores}")  # Verifica los resultados

            return proveedores  # Devolvemos directamente los proveedores sin modificaciones adicionales

        except Exception as e:
            print(f"Error al listar proveedores: {str(e)}")
            return []
    # Obtener un proveedor por su ID
    def obtener_proveedor_por_id(self, id):
        cursor = self.db.obtener_cursor()
        print(f"Obteniendo proveedor con ID: {id}")

        # Llamamos al procedimiento almacenado 'sp_obtener_proveedor_por_id'
        cursor.callproc('sp_obtener_proveedor_por_id', (id,))

        proveedor = None
        # Recuperar los resultados del procedimiento almacenado
        for result in cursor.stored_results():
            proveedor = result.fetchone()  # Obtener solo un proveedor (un único registro)
            print(f"Proveedor encontrado: {proveedor}")  # Verifica qué devuelve 'proveedor'

        # Verificar si proveedor es None o no tiene los datos esperados
        if proveedor is None:
            print(f"No se encontró proveedor con ID {id}")
            return None

        # Ya que el proveedor es un diccionario, no necesitamos acceder a los índices
        # Devolvemos el diccionario directamente
        proveedor_dict = {
            'id': proveedor['id'],
            'id_tpo_proveedor': proveedor['id_tpo_proveedor'],
            'dcmnto_prvdor': proveedor['dcmnto_prvdor'],
            'razon_social': proveedor['razon_social'],
            'rprsntante_prvdor': proveedor['rprsntante_prvdor'],
            'drccion_prvdor': proveedor['drccion_prvdor'],
            'correo_prvdor': proveedor['correo_prvdor'],
            'telefono_prvdor': proveedor['telefono_prvdor'],
            'contacto_prvdor': proveedor['contacto_prvdor'],
            'saldo_actual': proveedor['saldo_actual'],
            'compras_mes': proveedor['compras_mes'],
            'estdo_prvdor': proveedor['estdo_prvdor']
        }

        return proveedor_dict

    # Actualizar proveedor
    def actualizar_proveedor(self, id, id_tpo_proveedor, dcmnto_prvdor, razon_social, rprsntante_prvdor,
                             drccion_prvdor, correo_prvdor, telefono_prvdor, contacto_prvdor, saldo_actual,
                             compras_mes, estdo_prvdor):
        cursor = self.db.obtener_cursor()
        try:
            # Llamamos al procedimiento almacenado
            cursor.callproc('sp_actualizar_proveedor', (
                id, id_tpo_proveedor, dcmnto_prvdor, razon_social, rprsntante_prvdor,
                drccion_prvdor, correo_prvdor, telefono_prvdor, contacto_prvdor,
                saldo_actual, compras_mes, estdo_prvdor
            ))

            self.db.connection.commit()

            # Recuperar mensaje
            for result in cursor.stored_results():
                mensaje = result.fetchone()['mensaje']

            return mensaje

        except Exception as e:
            self.db.connection.rollback()  # Si ocurre un error, revertimos los cambios
            print(f"Error al actualizar el proveedor: {str(e)}")
            return f"Error al actualizar el proveedor: {str(e)}"


    # Eliminar un proveedor
    def eliminar_proveedor(self, id):
        try:
            cursor = self.db.obtener_cursor()

            # Verificar si el proveedor con el ID dado existe
            cursor.execute("SELECT id FROM proveedor WHERE id = %s", (id,))
            proveedor = cursor.fetchone()

            if proveedor is None:
                # Si no existe el proveedor, devolvemos un mensaje indicando que no se encontró
                return f"Proveedor con ID {id} no encontrado."

            # Si el proveedor existe, procedemos a eliminarlo
            cursor.execute("DELETE FROM proveedor WHERE id = %s", (id,))
            self.db.connection.commit()  # Hacemos commit después de la operación

            return "Proveedor eliminado exitosamente."
        except Exception as e:
            self.db.connection.rollback()  # Revertir cambios en caso de error
            return f"Error al eliminar proveedor: {str(e)}"



#--------------------------------------------------------------------------------

    # Método para insertar un tipo de proveedor
    def insertar_tipo_proveedor(self, descripcion_tpo, estado_ctgria):
        cursor = self.db.obtener_cursor()
        try:
            # Llamamos al procedimiento almacenado 'sp_crear_tipo_proveedor'
            cursor.callproc('sp_crear_tipo_proveedor', (descripcion_tpo, estado_ctgria))
            self.db.connection.commit()  # Hacemos commit después de la operación
            return "Tipo de proveedor creado exitosamente."
        except Exception as e:
            self.db.connection.rollback()  # Revertimos cambios en caso de error
            return f"Error al crear tipo de proveedor: {str(e)}"

    # Actualizar tipo_proveedor
    def actualizar_tipo_proveedor(self, id, descripcion_tpo, estado_ctgria):
        try:
            print(f"Iniciando actualización del tipo_proveedor con ID: {id}")
            cursor = self.db.obtener_cursor()

            # Llamar al procedimiento almacenado
            cursor.callproc('sp_actualizar_tipo_proveedor', (id, descripcion_tpo, estado_ctgria))
            print("Procedimiento almacenado ejecutado correctamente.")

            resultado_final = None
            for result in cursor.stored_results():
                resultado_final = result.fetchone()
                print(f"Resultado crudo del SP: {resultado_final}")

            if not resultado_final:
                print("No se recibió ningún resultado desde MySQL.")
                return "Error interno al procesar la actualización."

            resultado = resultado_final['resultado']
            mensaje = resultado_final['mensaje']
            print(f"Resultado: {resultado} | Mensaje: {mensaje}")

            # Confirmar cambios si fue actualizado
            if resultado == "ACTUALIZADO":
                self.db.connection.commit()
                return mensaje
            else:
                self.db.connection.rollback()
                return mensaje

        except Exception as e:
            self.db.connection.rollback()
            print(f"Error al actualizar tipo_proveedor: {str(e)}")
            return f"Error al actualizar tipo_proveedor: {str(e)}"

    def eliminar_tipo_proveedor(self, id):
        try:
            cursor = self.db.obtener_cursor()

            # Verificar si el tipo de proveedor existe antes de eliminar
            cursor.execute("SELECT COUNT(*) FROM tipo_proveedor WHERE id = %s", (id,))
            if cursor.fetchone()[0] == 0:
                return f"Tipo de proveedor con {id} no encontrado."

            # Llamar al procedimiento almacenado para eliminar el tipo_proveedor
            cursor.callproc('sp_eliminar_tipo_proveedor', (id,))
            self.db.connection.commit()
            return "Tipo de proveedor eliminado correctamente."
        except Exception as e:
            self.db.connection.rollback()
            return f"Error al eliminar tipo de proveedor: {str(e)}"

        # Obtener un tipo_proveedor por id (ejecuta el procedimiento almacenado)
    def obtener_tipo_proveedor_por_id(self, id):
        try:
            cursor = self.db.obtener_cursor()
            cursor.callproc('sp_obtener_tipo_proveedor_por_id', (id,))
            tipo_proveedor = None

            # Recuperamos los resultados del procedimiento almacenado
            for result in cursor.stored_results():
                tipo_proveedor = result.fetchone()

            # Verificamos si el resultado es válido
            if tipo_proveedor:
                return {
                    'id': tipo_proveedor['id'],
                        'descripcion_tpo': tipo_proveedor['descripcion_tpo'],
                        'estado_ctgria': tipo_proveedor['estado_ctgria']
                    }
            else:
                return None  # No se encontró el tipo de proveedor

        except Exception as e:
            print(f"Error al obtener tipo_proveedor: {str(e)}")
            return f"Error al obtener tipo_proveedor: {str(e)}"

        # Obtener todos los tipo_proveedor (ejecuta el procedimiento almacenado)
    def listar_tipo_proveedores(self):
        try:
            cursor = self.db.obtener_cursor()
            cursor.callproc('sp_listar_tipo_proveedores')
            tipo_proveedores = []

            # Iteramos sobre los resultados obtenidos del procedimiento almacenado
            for result in cursor.stored_results():
                tipo_proveedores = result.fetchall()

                # Convertimos los resultados a una lista de diccionarios
            return [{
                    'id': item['id'],
                    'descripcion_tpo': item['descripcion_tpo'],
                    'estado_ctgria': item['estado_ctgria']
                } for item in tipo_proveedores]

        except Exception as e:
            print(f"Error al listar tipo_proveedores: {str(e)}")
            return f"Error al listar tipo_proveedores: {str(e)}"

    # Eliminar tipo_proveedor
    def eliminar_tipo_proveedor(self, id):
        cursor = self.db.obtener_cursor()
        try:
            # Llamar al procedimiento almacenado para eliminar el tipo_proveedor
            cursor.callproc('sp_eliminar_tipo_proveedor', (id,))
            self.db.connection.commit()

            # Recuperar mensaje de éxito
            for result in cursor.stored_results():
                mensaje = result.fetchone()['mensaje']

            return mensaje

        except Exception as e:
            self.db.connection.rollback()
            print(f"Error al eliminar tipo proveedor: {str(e)}")
            return f"Error al eliminar tipo proveedor: {str(e)}"

    #---------------------------------------------------------------------------


    # Método para insertar un proveedor_item
    def insertar_proveedor_item(self, id_prvdor, referencia_elemnto, nmbre_elemnto,
                                dscrpcion_elemnto, und_elemnto, precio_venta):
        try:
            self.db.verificar_conexion()
            cursor = self.db.connection.cursor()

            # Llamar al procedimiento almacenado para insertar un proveedor_item
            cursor.callproc('sp_insertar_proveedor_item', (
                id_prvdor, referencia_elemnto, nmbre_elemnto,
                dscrpcion_elemnto, und_elemnto, precio_venta
            ))

            self.db.connection.commit()
            cursor.close()

            return "Proveedor Item insertado correctamente."
        except Exception as e:
            return f"Error al insertar proveedor item: {str(e)}"


    # Obtener un proveedor_item por su ID
    def obtener_proveedor_item_por_id(self, id):
        cursor = self.db.obtener_cursor()
        print(f"Obteniendo proveedor_item con ID: {id}")

        # Llamamos al procedimiento almacenado 'sp_obtener_proveedor_item_por_id'
        cursor.callproc('sp_obtener_proveedor_item_por_id', (id,))

        proveedor_item = None
        # Recuperamos los resultados del procedimiento almacenado
        for result in cursor.stored_results():
            proveedor_item = result.fetchone()  # Solo obtenemos un proveedor_item (un único registro)
            print(f"Proveedor item encontrado: {proveedor_item}")  # Verifica qué devuelve 'proveedor_item'

        # Verificamos si proveedor_item es None o no tiene los datos esperados
        if proveedor_item is None:
            print(f"No se encontró proveedor_item con ID {id}")
            return None

        # Si proveedor_item es una tupla, la convertimos a un diccionario usando las claves correspondientes
        proveedor_item_dict = {
            'id': proveedor_item['id'],
            'id_prvdor': proveedor_item['id_prvdor'],
            'referencia_elemnto': proveedor_item['referencia_elemnto'],
            'nmbre_elemnto': proveedor_item['nmbre_elemnto'],
            'dscrpcion_elemnto': proveedor_item['dscrpcion_elemnto'],
            'und_elemnto': proveedor_item['und_elemnto'],
            'precio_venta': float(proveedor_item['precio_venta']) if proveedor_item['precio_venta'] is not None else 0.0  # Convertir Decimal a float
        }

        return proveedor_item_dict

    # Obtener todos los proveedor_items (ejecuta el procedimiento almacenado)
    def listar_proveedor_items(self):
        try:
            cursor = self.db.obtener_cursor()
            cursor.callproc('sp_listar_proveedor_items')  # Llamamos al procedimiento almacenado

            proveedor_items = []
            # Iteramos sobre los resultados obtenidos del procedimiento almacenado
            for result in cursor.stored_results():
                proveedor_items = result.fetchall()

            # Convertimos los resultados a una lista de diccionarios
            return [{
                'id': item['id'],
                'id_prvdor': item['id_prvdor'],
                'referencia_elemnto': item['referencia_elemnto'],
                'nmbre_elemnto': item['nmbre_elemnto'],
                'dscrpcion_elemnto': item['dscrpcion_elemnto'],
                'und_elemnto': item['und_elemnto'],
                'precio_venta': float(item['precio_venta']) if item['precio_venta'] is not None else 0.0  # Convertimos Decimal a float
            } for item in proveedor_items]

        except Exception as e:
            print(f"Error al listar proveedor_items: {str(e)}")
            return f"Error al listar proveedor_items: {str(e)}"

    def actualizar_proveedor_item(self, id, id_prvdor, referencia_elemnto, nmbre_elemnto, dscrpcion_elemnto,
                                  und_elemnto, precio_venta):
        try:
            cursor = self.db.obtener_cursor()

            # Llamar al procedimiento almacenado para actualizar el proveedor_item
            cursor.callproc('sp_actualizar_proveedor_item', (
                id, id_prvdor, referencia_elemnto, nmbre_elemnto,
                dscrpcion_elemnto, und_elemnto, precio_venta
            ))

            self.db.connection.commit()

            # Recoger el resultado del procedimiento almacenado
            for result in cursor.stored_results():
                mensaje = result.fetchone()['mensaje']

            return mensaje

        except Exception as e:
            self.db.connection.rollback()  # Si ocurre un error, revertimos los cambios
            print(f"Error al actualizar el proveedor item: {str(e)}")
            return f"Error al actualizar el proveedor item: {str(e)}"


    # Eliminar proveedor_item
    def eliminar_proveedor_item(self, id):
        cursor = self.db.obtener_cursor()
        try:
            # Llamar al procedimiento almacenado para eliminar el proveedor_item
            cursor.callproc('sp_eliminar_proveedor_item', (id,))
            self.db.connection.commit()

            # Recuperar mensaje de éxito
            for result in cursor.stored_results():
                mensaje = result.fetchone()['mensaje']

            return mensaje

        except Exception as e:
            self.db.connection.rollback()
            print(f"Error al eliminar proveedor item: {str(e)}")
            return f"Error al eliminar proveedor item: {str(e)}"