import mysql.connector

class MySQLConexion:
    def __init__(self, host, port, user, password, database):
        """
        Establece la conexión a la base de datos MySQL.
        """
        self.connection = None
        self.cursor = None
        self.config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database
        }
        self.conectar()

    def conectar(self):
        """
        Establece la conexión con la base de datos MySQL utilizando los parámetros configurados.
        """
        try:
            self.connection = mysql.connector.connect(**self.config)
            self.cursor = self.connection.cursor(dictionary=True)
            print(f"Conexión exitosa a la base de datos {self.config['database']} en {self.config['host']}:{self.config['port']}.")
        except mysql.connector.Error as err:
            print(f"Error al conectar a la base de datos: {err}")
            self.connection = None
            self.cursor = None

    def cerrar_conexion(self):
        """
        Cierra la conexión a la base de datos MySQL.
        """
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()
            print("Conexión cerrada correctamente.")

    def verificar_conexion(self):
        """
        Verifica si la conexión es válida, y la reconecta si es necesario.
        """
        if not self.connection or not self.connection.is_connected():
            print("Reconectando a la base de datos...")
            self.conectar()
            if not self.connection or not self.connection.is_connected():
                raise Exception("No se pudo reconectar a la base de datos.")

    def obtener_cursor(self):
        """
        Obtiene el cursor para ejecutar las consultas.
        """
        self.verificar_conexion()
        return self.cursor
