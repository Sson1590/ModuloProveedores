from flask import Flask, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint
import os
from shared.MySQLConexion import MySQLConexion  # Importa la clase de conexión
from ProveedorCrud import ProveedorCrud  # Importa la clase de CRUD de proveedores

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

# Crear una instancia del CRUD de proveedores con la conexión
proveedor_crud = ProveedorCrud(conexion_db)

# Swagger UI Setup
SWAGGER_URL = '/swagger'  # URL donde estará disponible la documentación Swagger
API_URL = '/static/swagger.json'  # Aquí se debería definir la ruta de tu archivo Swagger JSON

# Configura Swagger UI en Flask
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "SophyFarm API"}
)

# Ejecutar la creación de tablas al inicio
def ejecutar_creacion_tablas():
    try:
        cursor = conexion_db.obtener_cursor()  # Obtiene el cursor
        cursor.callproc('sp_crear_tablas')  # Llama al procedimiento almacenado para crear las tablas
        conexion_db.connection.commit()  # Asegúrate de hacer commit
        print("Tablas creadas exitosamente.")
    except Exception as e:
        conexion_db.connection.rollback()  # Si ocurre un error, revertir cambios
        print(f"Error al crear las tablas: {str(e)}")


# Registra el Blueprint de Swagger UI en tu aplicación Flask
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

# Rutas de la API de proveedores
@app.route('/proveedores', methods=['POST'])
def agregar_proveedor():
    data = request.get_json()  # Recibe los datos en formato JSON
    result = proveedor_crud.insertar_proveedor(
        data['id_tpo_proveedor'], data['dcmnto_prvdor'], data['razon_social'],
        data.get('rprsntante_prvdor', ''), data.get('drccion_prvdor', ''),
        data.get('correo_prvdor', ''), data.get('telefono_prvdor', ''),
        data.get('contacto_prvdor', ''), data.get('saldo_actual', 0),
        data.get('compras_mes', 0), data.get('estdo_prvdor', 'A')
    )
    return jsonify({"message": result})



#Obtener todos los proveedores

@app.route('/proveedores', methods=['GET'])
def obtener_proveedores():
    proveedores = proveedor_crud.listar_proveedores()  # Llamamos a la función para listar los proveedores
    print(f"Proveedores obtenidos en el backend: {proveedores}")  # Depuración adicional

    if proveedores:
        return jsonify(proveedores), 200    # Si encontramos proveedores, los devolvemos en formato JSON
    else:
        print("No se encontraron proveedores en el backend")  # Depuración adicional
        return jsonify({"message": "No se encontraron proveedores"}), 404  # Si no encontramos proveedores


#Obtener proveedor por id
@app.route('/proveedores/<int:id>', methods=['GET'])
def obtener_proveedor(id):
    proveedor = proveedor_crud.obtener_proveedor_por_id(id)

    if proveedor:
        return jsonify(proveedor)  # Si encontramos el proveedor, lo devolvemos
    else:
        print(f"No se encontró proveedor con ID {id}")  # Mensaje de depuración adicional
        return jsonify({"message": "Proveedor no encontrado"}), 404  # Si no se encuentra el proveedor

@app.route('/proveedores/<int:id>', methods=['PUT'])
def actualizar_proveedor(id):
    data = request.get_json()  # Obtener datos del cuerpo de la solicitud
    msg = proveedor_crud.actualizar_proveedor(
        id,
        data.get('id_tpo_proveedor'), data.get('dcmnto_prvdor'),
        data.get('razon_social'), data.get('rprsntante_prvdor'),
        data.get('drccion_prvdor'), data.get('correo_prvdor'),
        data.get('telefono_prvdor'), data.get('contacto_prvdor'),
        data.get('saldo_actual'), data.get('compras_mes'),
        data.get('estdo_prvdor')
    )

    low = (msg or '').lower()
    if 'no encontrado' in low:
        return jsonify({'message': msg}), 404
    if 'actualizado' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500


@app.route('/proveedores/<int:id>', methods=['POST'])
def eliminar_proveedor(id):
    result = proveedor_crud.eliminar_proveedor(id)
    return jsonify({"message": result})

#-----------------------------------------------------------------------------------

# Ruta para crear un tipo de proveedor
@app.route('/tipo_proveedor', methods=['POST'])
def agregar_tipo_proveedor():
    data = request.get_json()  # Recibe los datos en formato JSON
    descripcion_tpo = data['descripcion_tpo']
    estado_ctgria = data['estado_ctgria']

    # Llamamos al método 'insertar_tipo_proveedor' de la clase ProveedorCrud
    result = proveedor_crud.insertar_tipo_proveedor(descripcion_tpo, estado_ctgria)

    return jsonify({"message": result})

# Rutas para obtener tipo_proveedor por id y todos los tipo_proveedores
@app.route('/tipo_proveedor/<int:id>', methods=['GET'])
def obtener_tipo_proveedor(id):
    tipo_proveedor = proveedor_crud.obtener_tipo_proveedor_por_id(id)
    if tipo_proveedor:
        return jsonify(tipo_proveedor)
    else:
        return jsonify({"message": "Tipo proveedor no encontrado"}), 404

@app.route('/tipo_proveedor', methods=['GET'])
def obtener_tipo_proveedores():
    tipo_proveedores = proveedor_crud.listar_tipo_proveedores()
    return jsonify(tipo_proveedores)

@app.route('/tipo_proveedor/<int:id>', methods=['POST'])
def eliminar_tipo_proveedor(id):
    msg = proveedor_crud.eliminar_tipo_proveedor(id)

    low = (msg or '').lower()
    if 'no encontrado' in low:
        return jsonify({'message': msg}), 404
    if 'eliminado' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500

@app.route('/tipo_proveedor/<int:id>', methods=['PUT'])
def actualizar_tipo_proveedor(id):
    data = request.get_json()
    descripcion_tpo = data.get('descripcion_tpo')
    estado_ctgria = data.get('estado_ctgria')

    print(f"Recibida solicitud PUT /tipo_proveedor/{id}")
    resultado = proveedor_crud.actualizar_tipo_proveedor(id, descripcion_tpo, estado_ctgria)
    print(f"Resultado final: {resultado}")

    if "no existe" in resultado.lower():
        return jsonify({"message": resultado}), 404
    elif "actualizado" in resultado.lower():
        return jsonify({"message": resultado}), 200
    else:
        return jsonify({"message": resultado}), 500



#----------------------------------------------------------------------------------------------------

# Ruta de la API para insertar un proveedor_item
@app.route('/proveedor_item', methods=['POST'])
def agregar_proveedor_item():
    data = request.get_json()  # Recibe los datos en formato JSON

    # Llamar al método de CRUD para insertar el proveedor_item
    result = proveedor_crud.insertar_proveedor_item(
        data['id_prvdor'], data['referencia_elemnto'], data['nmbre_elemnto'],
        data['dscrpcion_elemnto'], data['und_elemnto'], data['precio_venta']
    )

    return jsonify({"message": result})


# Rutas para obtener proveedor_item por id y todos los proveedor_items
@app.route('/proveedor_item/<int:id>', methods=['GET'])
def obtener_proveedor_item(id):
    print(f"Recibiendo solicitud para obtener proveedor_item con ID: {id}")  # Imprimimos el ID recibido
    proveedor_item = proveedor_crud.obtener_proveedor_item_por_id(id)

    if proveedor_item:
        print(f"Proveedor item encontrado: {proveedor_item}")  # Imprimimos el proveedor encontrado
        return jsonify(proveedor_item)
    else:
        print(f"No se encontró proveedor_item con ID {id}")  # Imprimimos si no se encontró
        return jsonify({"message": "Proveedor item no encontrado"}), 404


@app.route('/proveedor_item', methods=['GET'])
def obtener_proveedor_items():
    proveedor_items = proveedor_crud.listar_proveedor_items()
    return jsonify(proveedor_items)

@app.route('/proveedor_item/<int:id>', methods=['PUT'])
def actualizar_proveedor_item(id):
    data = request.get_json()
    msg = proveedor_crud.actualizar_proveedor_item(
        id,
        data.get('id_prvdor'), data.get('referencia_elemnto'),
        data.get('nmbre_elemnto'), data.get('dscrpcion_elemnto'),
        data.get('und_elemnto'), data.get('precio_venta')
    )

    low = (msg or '').lower()
    if 'no encontrado' in low or 'no existe' in low:
        return jsonify({'message': msg}), 404
    if 'actualizado' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500

@app.route('/proveedor_item/<int:id>', methods=['POST'])
def eliminar_proveedor_item(id):
    msg = proveedor_crud.eliminar_proveedor_item(id)

    low = (msg or '').lower()
    if 'no encontrado' in low:
        return jsonify({'message': msg}), 404
    if 'eliminado' in low:
        return jsonify({'message': msg}), 200
    return jsonify({'message': msg}), 500




# Si ejecutas la app Flask, Swagger estará disponible en /swagger
if __name__ == '__main__':
    ejecutar_creacion_tablas()  # Ejecuta la creación de las tablas al iniciar
    app.run(port=5000, debug=True)
