from modelo_conexion.conexionbd import ConexionBD


class UsuarioDAO:
    def validar(self, nickname, password):
        if not nickname or not password:
            return None

        bd = ConexionBD()
        try:
            conn = bd.conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT nickname, nombre FROM mantenimientoo.fn_validar_usuario(%s, %s)",
                    (nickname.strip(), password),
                )
                fila = cur.fetchone()
            bd.confirmar()
            if not fila:
                return None
            return {
                "nickname": fila["nickname"].strip() if isinstance(fila.get("nickname"), str) else fila.get("nickname"),
                "nombre": fila["nombre"].strip() if isinstance(fila.get("nombre"), str) else fila.get("nombre"),
            }
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()