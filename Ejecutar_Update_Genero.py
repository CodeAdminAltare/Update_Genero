import configparser
from logging import config
import logging
import pyodbc
import sys
import os

# Nombre del archivo de configuración
CONFIG_FILE = 'config.ini'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M',
    filename='update_genero.log'
)

def exec_select_residentes_con_datos_incompletos():
    
    result = False

    config = configparser.ConfigParser()
    
    # Manejar la ruta en caso de ser un ejecutable empaquetado por PyInstaller
    if getattr(sys, 'frozen', False):
        # Si está congelado (ejecutable), el archivo de config debe estar junto al .exe
        application_path = os.path.dirname(sys.executable)
    else:
        # Si es un script normal, usa la ruta del script
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    config_path = os.path.join(application_path, CONFIG_FILE)
    
    if not os.path.exists(config_path):
        logging.error(f"Error: Archivo de configuración no encontrado en: {config_path}")
        return result

    config.read(config_path)

    # 2. Obtener Credenciales
    try:
        settings = config['sqlserver']
        server = settings['server']
        database = settings['database']
        
    except KeyError as e:
        logging.error(f"Error: Faltan claves en la sección [sqlserver] del archivo {CONFIG_FILE}. Clave faltante: {e}")
        return result
    
    connection = None
    try:

        conn_str = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'Trusted_Connection=yes;'
            # f'UID={username};'
            # f'PWD={password};'
        )
        
        print(f"Intentando conectar a {server}/{database}...")
        connection = pyodbc.connect(conn_str,autocommit=True)
        cursor = connection.cursor()
        logging.info("Conexion exitosa.")
        cursor = connection.cursor()
        sp_name = '[sp_Get_Residentes_ConDatosIncompletos]' # Nombre del SP de consulta
        logging.info(f"\n--- CONSULTANDO DATOS ---\nEjecutando procedimiento almacenado: {sp_name}...")
        
        # Ejecutar el procedimiento de consulta
        sql_command = f'EXEC {sp_name}'
        cursor.execute(sql_command)
        
        columns = [column[0] for column in cursor.description]
        
        rows = cursor.fetchall()
        
        logging.info("Consulta ejecutada exitosamente.")
        
        if not rows:
            logging.info("El procedimiento no devolvió registros.")
            return result

     
        logging.info(f"Total de registros encontrados: {len(rows)}\n")
        
        
        logging.info(" | ".join(columns))
        logging.info("-" * (sum(len(c) for c in columns) + len(columns) * 3)) 

        for row in rows:
            logging.info(" | ".join(map(str, row)))
        result = True
        return result
    except pyodbc.Error as ex:
        sqlstate = ex.args[0]
        logging.error(f"Error de SQL Server al consultar: {sqlstate}")
        logging.error(f"Detalles: {ex}")
    except Exception as e:
        logging.error(f"Ocurrió un error inesperado al consultar: {e}")


def exec_update_datos():
  
    result = False
   
    config = configparser.ConfigParser()
    
    # Manejar la ruta en caso de ser un ejecutable empaquetado por PyInstaller
    if getattr(sys, 'frozen', False):
        # Si está congelado (ejecutable), el archivo de config debe estar junto al .exe
        application_path = os.path.dirname(sys.executable)
    else:
        # Si es un script normal, usa la ruta del script
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    config_path = os.path.join(application_path, CONFIG_FILE)
    
    if not os.path.exists(config_path):
        logging.error(f"Error: Archivo de configuración no encontrado en: {config_path}")
        return result

    config.read(config_path)

    # 2. Obtener Credenciales
    try:
        settings = config['sqlserver']
        server = settings['server']
        database = settings['database']
 
    except KeyError as e:
        logging.error(f"Error: Faltan claves en la sección [sqlserver] del archivo {CONFIG_FILE}. Clave faltante: {e}")
        return result

    # 3. Conexión a la Base de Datos
    connection = None
    try:
        # Cadena de conexión usando el Driver ODBC de SQL Server
        # Asegúrate de usar el nombre correcto de tu driver (e.g., 'ODBC Driver 17 for SQL Server')
        conn_str = (
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'Trusted_Connection=yes;'
        
        )
        
        print(f"Intentando conectar a {server}/{database}...")
        connection = pyodbc.connect(conn_str,autocommit=True)
        cursor = connection.cursor()
        logging.info("Conexion exitosa.")

        # 4. Ejecutar Procedimiento Almacenado
        sp_name = '[sp_Residentes_ActualizarDatosResiplus]'
        logging.info(f"Ejecutando procedimiento almacenado: {sp_name}...")
        
        # Uso de la instrucción EXEC para llamar al SP sin parámetros
        sql_command = f'EXEC {sp_name}'
        cursor.execute(sql_command)
        
        # Commit para confirmar las acciones del SP en la DB. HA SIDO QUITADO
        # connection.commit()
        logging.info("Procedimiento ejecutado y cambios confirmados.")
        result = True
        return result
    
    except pyodbc.Error as ex:
        sqlstate = ex.args[0]       
        logging.error(f"Error de SQL Server: {sqlstate}")
        
        logging.error(f"Detalles: {ex}")
    except Exception as e:
        logging.error(f"Ocurrió un error inesperado: {e}")
    finally:
        # Asegurar el cierre de la conexión
        if connection:
            connection.close()
            logging.info("Conexion cerrada.")


def main():
    if not exec_select_residentes_con_datos_incompletos():
        logging.info("No se han encontrado residentes. Fin del procedimiento")
        return 
    logging.info("Consulta realizada correctamente")
        
    if not exec_update_datos():
        logging.error("Error en el update")
        return
    logging.info("Fin del procedimiento")

if __name__ == "__main__":
    main()