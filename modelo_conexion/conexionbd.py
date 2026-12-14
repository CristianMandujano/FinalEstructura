import os
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

load_dotenv()


class ConexionBD:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.dbname = os.getenv("DB_NAME", "bdempresa")
        self.user = os.getenv("DB_USER", "postgres")
        self.password = os.getenv("DB_PASSWORD", "")
        self.conexion = None
        self.avisos = []

    def conectar(self):
        if self.conexion is None or self.conexion.closed:
            self.avisos = []
            self.conexion = psycopg.connect(
                host=self.host,
                port=self.port,
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                row_factory=dict_row,
            )
            self.conexion.add_notice_handler(self._capturar_aviso)
        return self.conexion

    def _capturar_aviso(self, diag):
        if diag and diag.message_primary:
            self.avisos.append(diag.message_primary)

    def obtener_avisos(self):
        return list(self.avisos)

    def limpiar_avisos(self):
        self.avisos = []

    def obtener_conexion(self):
        return self.conectar()

    def confirmar(self):
        if self.conexion and not self.conexion.closed:
            self.conexion.commit()

    def deshacer(self):
        if self.conexion and not self.conexion.closed:
            self.conexion.rollback()

    def desconectar(self):
        if self.conexion and not self.conexion.closed:
            self.conexion.close()
        self.conexion = None