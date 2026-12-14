from decimal import Decimal, InvalidOperation
from modelo_conexion.conexionbd import ConexionBD


class ProductoDAO:
    @staticmethod
    def _normalizar_producto(fila):
        if not fila:
            return None
        return {
            "clave": fila["clave"].strip() if isinstance(fila.get("clave"), str) else fila.get("clave"),
            "descripcion": fila["descripcion"].strip() if isinstance(fila.get("descripcion"), str) else fila.get("descripcion"),
            "unidad": fila["unidad"].strip() if isinstance(fila.get("unidad"), str) else fila.get("unidad"),
            "precio": fila.get("precio"),
            "existencia": fila.get("existencia"),
        }

    @staticmethod
    def _a_decimal(precio):
        if isinstance(precio, Decimal):
            return precio
        try:
            return Decimal(str(precio).replace("$", "").replace(",", "").strip())
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("El precio debe ser un valor numérico válido.") from exc

    def consultar(self):
        bd = ConexionBD()
        try:
            conn = bd.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_consultar_productos()")
                filas = cur.fetchall()
            bd.confirmar()
            return [self._normalizar_producto(f) for f in filas]
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()

    def buscar(self, clave):
        bd = ConexionBD()
        try:
            conn = bd.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_buscar_producto(%s)", (clave,))
                fila = cur.fetchone()
            bd.confirmar()
            return self._normalizar_producto(fila)
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        bd = ConexionBD()
        try:
            precio_dec = self._a_decimal(precio)
            conn = bd.conectar()
            bd.limpiar_avisos()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_insertar_producto(%s, %s, %s, %s::numeric::money, %s)",
                    (clave, descripcion, unidad, precio_dec, int(existencia)),
                )
            bd.confirmar()
            avisos = bd.obtener_avisos()
            return " | ".join(avisos) if avisos else "Producto insertado correctamente."
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        bd = ConexionBD()
        try:
            precio_dec = self._a_decimal(precio)
            conn = bd.conectar()
            bd.limpiar_avisos()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_modificar_producto(%s, %s, %s, %s::numeric::money, %s)",
                    (clave, descripcion, unidad, precio_dec, int(existencia)),
                )
            bd.confirmar()
            avisos = bd.obtener_avisos()
            return " | ".join(avisos) if avisos else "Producto modificado correctamente."
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()

    def eliminar(self, clave):
        bd = ConexionBD()
        try:
            conn = bd.conectar()
            bd.limpiar_avisos()
            with conn.cursor() as cur:
                cur.execute("CALL inventarios.sp_eliminar_producto(%s)", (clave,))
            bd.confirmar()
            avisos = bd.obtener_avisos()
            return " | ".join(avisos) if avisos else "Producto eliminado correctamente."
        except Exception:
            bd.deshacer()
            raise
        finally:
            bd.desconectar()