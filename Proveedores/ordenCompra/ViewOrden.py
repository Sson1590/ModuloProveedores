from flask import Flask, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint
from shared.MySQLConexion import MySQLConexion  # Importa la clase de conexión
from OrdenesCrud import OrdenesCrud  # Importa la clase de CRUD de órdenes de compra

app = Flask(__name__)

# Configuración de la conexión a la base de datos
config_db = {
    'host': '127.0.0.1',  # Dirección IP de tu servidor MySQL
    'port': 3306,         # Puerto de MySQL (por defecto 3306)
    'user': 'root',       # Usuario de MySQL
    'password': 'jeisson30092006',  # Contraseña de MySQL
    'database': 'sophyfarm'  # Nombre de la base de datos
}

# Crear una instancia de la conexión a la base de datos
conexion_db = MySQLConexion(**config_db)

# Crear una instancia del CRUD de órdenes de compra con la conexión
ordenes_crud = OrdenesCrud(conexion_db)

SWAGGER_URL = '/swagger'
API_URL = '/static/swagger_ordenes.json'

swaggerui_ordenes = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "SophyFarm - Órdenes de compra"}
)

app.register_blueprint(swaggerui_ordenes, url_prefix=SWAGGER_URL)

# Ejecutar la creación de tablas al inicio
def ejecutar_creacion_tablas():
    try:
        cursor = conexion_db.obtener_cursor()  # Obtiene el cursor
        cursor.callproc('sp_crear_tablas_orden_compra')  # Llama al procedimiento almacenado para crear las tablas de órdenes de compra
        conexion_db.connection.commit()  # Asegúrate de hacer commit
        print("Tablas de orden_compra creadas exitosamente.")
    except Exception as e:
        conexion_db.connection.rollback()  # Si ocurre un error, revertir cambios
        print(f"Error al crear las tablas de orden_compra: {str(e)}")




# -------------------------------------- RUTAS DE ORDENES DE COMPRA --------------------------------------

@app.route('/orden_compra', methods=['POST'])
def crear_orden_compra():
    data = request.get_json()  # Obtener los datos del cuerpo de la solicitud

    # Llamar al método de CRUD para crear la orden de compra
    result = ordenes_crud.crear_orden_compra(
        data['id_proveedor'],
        data['fcha_cmpra'],
        data['vlor_brto'],
        data['vlor_dscto'],
        data['vlor_impsto'],
        data['vlor_nto'],
        data['estdo_cmpra'],
        data['obsvciones']
    )

    # Devolver la respuesta al cliente según el resultado
    if "no encontrado" in result.lower():
        return jsonify({"message": result}), 404
    if "creada" in result.lower():
        return jsonify({"message": result}), 200
    return jsonify({"message": result}), 500


# Obtener orden de compra por id
@app.route('/orden_compra/<int:id_orden_compra>', methods=['GET'])
def obtener_orden_compra(id_orden_compra):
    print(f"Recibiendo la solicitud con id_orden_compra: {id_orden_compra}")

    # Llamamos al método para obtener la orden de compra por ID
    orden_compra = ordenes_crud.obtener_orden_compra_por_id(id_orden_compra)

    # Depuración: Imprimir el resultado recibido para asegurarnos de que los datos son correctos
    print(f"Resultado recibido del método: {orden_compra}")

    if orden_compra:  # Si encontramos la orden de compra
        return jsonify(orden_compra), 200  # Retornamos los resultados como JSON
    else:
        print(f"No se encontró orden de compra con ID {id_orden_compra}")  # Mensaje de depuración adicional
        return jsonify({"mensaje": "Orden de compra no encontrada"}), 404  # Si no se encuentra la orden



@app.route('/orden_compra', methods=['GET'])
def obtener_ordenes_compra():
    print("Recibiendo solicitud para obtener todas las órdenes de compra")

    # Llamamos al método para listar todas las órdenes de compra
    ordenes_compra = ordenes_crud.listar_ordenes_compra()

    # Depuración: Verificamos el resultado que obtenemos del método
    print(f"Órdenes de compra obtenidas: {ordenes_compra}")

    # Si encontramos órdenes de compra
    if ordenes_compra:
        return jsonify(ordenes_compra), 200  # Retornamos las órdenes de compra en formato JSON
    else:
        print("No se encontraron órdenes de compra")  # Mensaje de depuración
        return jsonify({"message": "No se encontraron órdenes de compra"}), 404  # Si no se encuentran


# Ruta para actualizar una orden de compra
@app.route('/orden_compra/<int:id>', methods=['PUT'])
def actualizar_orden_compra(id):
    data = request.get_json()  # Obtener datos del cuerpo de la solicitud
    msg = ordenes_crud.actualizar_orden_compra(
        id,
        data.get('id_prvdor'),
        data.get('fcha_cmpra'),
        data.get('vlor_brto'),
        data.get('vlor_dscto'),
        data.get('vlor_impsto'),
        data.get('vlor_nto'),
        data.get('estdo_cmpra'),
        data.get('obsvciones')
    )

    low = (msg or '').lower()
    if 'no encontrado' in low or 'no existe' in low:
        return jsonify({'message': msg}), 404
    if 'actualizado' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500


# Ruta para eliminar una orden de compra
@app.route('/orden_compra/<int:id_orden_compra>', methods=['POST'])
def eliminar_orden_compra(id_orden_compra):
    msg = ordenes_crud.eliminar_orden_compra(id_orden_compra)

    low = (msg or '').lower()
    if 'no encontrada' in low or 'no encontrado' in low:
        return jsonify({'message': msg}), 404
    if 'eliminada' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500


#------------------------------------------------------------------------------------------------------------

@app.route('/orden_compra_det', methods=['POST'])
def crear_orden_compra_det():
    data = request.get_json()

    result = ordenes_crud.crear_orden_compra_det(
        data['id_compra'],          # OJO: este nombre debe coincidir con el JSON
        data['cntdad_elemnto'],     # nombre del campo que mandes desde Postman
        data['costo_untario']
    )

    low = (result or '').lower()
    if 'no encontrada' in low or 'no encontrado' in low:
        return jsonify({'message': result}), 404
    if 'creado' in low or 'creado exitosamente' in low or 'detalle de orden de compra creado' in low:
        return jsonify({'message': result}), 200
    return jsonify({'message': result}), 500

@app.route('/orden_compra_det/<int:id_detalle>', methods=['GET'])
def obtener_orden_compra_det(id_detalle):
    print(f"Recibiendo la solicitud con id_detalle: {id_detalle}")

    detalle = ordenes_crud.obtener_orden_compra_det_por_id(id_detalle)

    print(f"Resultado recibido del método: {detalle}")

    # Si hubo un error en el CRUD (string de error)
    if isinstance(detalle, str):
        return jsonify({"message": detalle}), 500

    if detalle:
        return jsonify(detalle), 200
    else:
        print(f"No se encontró detalle de orden de compra con ID {id_detalle}")
        return jsonify({"mensaje": "Detalle de orden de compra no encontrado"}), 404


@app.route('/orden_compra_det', methods=['GET'])
def obtener_ordenes_compra_det():
    print("Recibiendo solicitud para obtener todos los detalles de órdenes de compra")

    detalles = ordenes_crud.listar_ordenes_compra_det()

    print(f"Detalles de órdenes de compra obtenidos: {detalles}")

    if isinstance(detalles, str):
        # Es un mensaje de error
        return jsonify({"message": detalles}), 500

    if detalles:
        return jsonify(detalles), 200
    else:
        print("No se encontraron detalles de órdenes de compra")
        return jsonify({"message": "No se encontraron detalles de órdenes de compra"}), 404


@app.route('/orden_compra_det/<int:id_detalle>', methods=['PUT'])
def actualizar_orden_compra_det(id_detalle):
    data = request.get_json()

    msg = ordenes_crud.actualizar_orden_compra_det(
        id_detalle,
        data.get('id_compra'),
        data.get('cntdad_elemnto'),
        data.get('costo_untario')
    )

    low = (msg or '').lower()

    if 'no encontrado' in low or 'no encontrada' in low or 'no existe' in low:
        return jsonify({'message': msg}), 404
    if 'actualizado' in low:
        return jsonify({'message': msg}), 200

    # Cualquier otro mensaje se toma como error interno o error SQLSTATE
    return jsonify({'message': msg}), 500

@app.route('/orden_compra_det/<int:id_detalle>', methods=['POST'])
def eliminar_orden_compra_det(id_detalle):
    msg = ordenes_crud.eliminar_orden_compra_det(id_detalle)

    low = (msg or '').lower()

    if 'no encontrado' in low:
        return jsonify({'message': msg}), 404
    if 'eliminado' in low:
        return jsonify({'message': msg}), 200

    return jsonify({'message': msg}), 500


# Si ejecutas la app Flask, Swagger estará disponible en /swagger
if __name__ == '__main__':
    ejecutar_creacion_tablas()
    app.run(port=5001, debug=True)
