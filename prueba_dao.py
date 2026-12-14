from modelo_dao.producto_dao import ProductoDAO


def main():
    dao = ProductoDAO()

    print("--- 1. Consultar productos iniciales ---")
    productos = dao.consultar()
    print(productos)
    print("Conexión cerrada tras consultar.\n")

    print("--- 2. Insertar producto de prueba ---")
    msg_ins = dao.insertar("TST001", "Producto de prueba", "PZA", "25.50", 10)
    print("Mensaje:", msg_ins)
    print("Conexión cerrada tras insertar.\n")

    print("--- 3. Modificar producto de prueba ---")
    msg_mod = dao.modificar("TST001", "Producto prueba editado", "CAJ", "40.00", 5)
    print("Mensaje:", msg_mod)
    print("Conexión cerrada tras modificar.\n")

    print("--- 4. Buscar producto de prueba ---")
    encontrado = dao.buscar("TST001")
    print("Encontrado:", encontrado)
    print("Conexión cerrada tras buscar.\n")

    print("--- 5. Eliminar producto de prueba ---")
    msg_eli = dao.eliminar("TST001")
    print("Mensaje:", msg_eli)
    print("Conexión cerrada tras eliminar.\n")

    print("--- 6. Prueba de campo vacío (debe avisar y no guardar) ---")
    try:
        msg_vacio = dao.insertar("TST002", "", "PZA", "10.00", 1)
        print("Mensaje campo vacío:", msg_vacio)
    except Exception as exc:
        print("Excepción controlada (no guardó):", exc)
    print("Conexión cerrada tras prueba de campo vacío.")


if __name__ == "__main__":
    main()