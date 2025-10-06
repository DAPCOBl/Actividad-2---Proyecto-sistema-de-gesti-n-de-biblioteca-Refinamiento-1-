from collections import deque
import sys


# -------------------------
# Clases del dominio
# -------------------------
class Libro:
    """Representa un libro en la biblioteca."""
    def __init__(self, isbn: str, titulo: str, autor: str, anio_publicacion):
        self.isbn = str(isbn)
        self.titulo = titulo
        self.autor = autor
        self.anio_publicacion = anio_publicacion
        self.estado = "disponible"     # "disponible" o "prestado"
        self.lista_espera = deque()    # cola de objetos Usuario

    def __str__(self):
        return (f"ISBN: {self.isbn} | Título: {self.titulo} | Autor: {self.autor} | "
                f"Año: {self.anio_publicacion} | Estado: {self.estado}")


class Usuario:
    """Representa un usuario de la biblioteca."""
    def __init__(self, id_usuario: str, nombre: str):
        self.id_usuario = str(id_usuario)
        self.nombre = nombre
        self.libros_prestados = []  # lista de ISBNs

    def __str__(self):
        return f"ID: {self.id_usuario} | Nombre: {self.nombre} | Libros prestados: {len(self.libros_prestados)}"


# -------------------------
# Lógica de la Biblioteca
# -------------------------
class Biblioteca:
    """Clase que gestiona el catálogo de libros y la lista de usuarios."""
    def __init__(self):
        self.catalogo_libros = []  # list[Libro]
        self.lista_usuarios = []   # list[Usuario]

    # -------------------------
    # Operaciones sobre libros
    # -------------------------
    def agregar_libro(self, isbn, titulo, autor, anio):
        """Agrega un libro nuevo si el ISBN no existe."""
        if self.buscar_libro_por_isbn(isbn):
            print("⚠️  Ya existe un libro con ese ISBN.")
            return False
        nuevo = Libro(isbn, titulo, autor, anio)
        self.catalogo_libros.append(nuevo)
        print(f"✅ Libro '{titulo}' agregado correctamente.")
        return True

    def buscar_libro_por_isbn(self, isbn):
        """Retorna el objeto Libro con el ISBN dado o None."""
        return next((l for l in self.catalogo_libros if l.isbn == str(isbn)), None)

    def listar_libros(self):
        """Muestra todos los libros registrados."""
        if not self.catalogo_libros:
            print("📭 No hay libros en el catálogo.")
            return
        print("\n--- Catálogo de Libros ---")
        for l in self.catalogo_libros:
            print(l)

    def listar_libros_disponibles(self):
        """Lista libros que están disponibles."""
        disponibles = [l for l in self.catalogo_libros if l.estado == "disponible"]
        if not disponibles:
            print("ℹ️ No hay libros disponibles en este momento.")
            return
        print("\n--- Libros Disponibles ---")
        for l in disponibles:
            print(l)

    def actualizar_libro(self, isbn, nuevo_titulo=None, nuevo_autor=None, nuevo_anio=None):
        libro = self.buscar_libro_por_isbn(isbn)
        if not libro:
            print("❌ Libro no encontrado.")
            return False
        if nuevo_titulo:
            libro.titulo = nuevo_titulo
        if nuevo_autor:
            libro.autor = nuevo_autor
        if nuevo_anio:
            libro.anio_publicacion = nuevo_anio
        print(f"✏️ Libro {isbn} actualizado.")
        return True

    def eliminar_libro(self, isbn):
        libro = self.buscar_libro_por_isbn(isbn)
        if not libro:
            print("❌ Libro no encontrado.")
            return False
        if libro.estado == "prestado":
            print("⚠️ No se puede eliminar: el libro está prestado.")
            return False
        self.catalogo_libros.remove(libro)
        print(f"🗑️ Libro '{libro.titulo}' eliminado del catálogo.")
        return True

    # -------------------------
    # Operaciones sobre usuarios
    # -------------------------
    def registrar_usuario(self, id_usuario, nombre):
        if self.buscar_usuario_por_id(id_usuario):
            print("⚠️ Ya existe un usuario con ese ID.")
            return False
        u = Usuario(id_usuario, nombre)
        self.lista_usuarios.append(u)
        print(f"✅ Usuario '{nombre}' registrado correctamente.")
        return True

    def buscar_usuario_por_id(self, id_usuario):
        return next((u for u in self.lista_usuarios if u.id_usuario == str(id_usuario)), None)

    def listar_usuarios(self):
        if not self.lista_usuarios:
            print("📭 No hay usuarios registrados.")
            return
        print("\n--- Lista de Usuarios ---")
        for u in self.lista_usuarios:
            print(u)

    def actualizar_usuario(self, id_usuario, nuevo_nombre=None):
        u = self.buscar_usuario_por_id(id_usuario)
        if not u:
            print("❌ Usuario no encontrado.")
            return False
        if nuevo_nombre:
            u.nombre = nuevo_nombre
        print(f"✏️ Usuario {id_usuario} actualizado.")
        return True

    def eliminar_usuario(self, id_usuario):
        usuario = self.buscar_usuario_por_id(id_usuario)
        if not usuario:
            print("❌ Usuario no encontrado.")
            return False
        if usuario.libros_prestados:
            print("⚠️ No se puede eliminar: el usuario tiene libros prestados.")
            return False
        self.lista_usuarios.remove(usuario)
        print(f"🗑️ Usuario '{usuario.nombre}' eliminado.")
        return True

    # -------------------------
    # Préstamos y devoluciones
    # -------------------------
    def prestar_libro(self, isbn, id_usuario, preguntar_lista_espera=True):
        """Intenta prestar un libro a un usuario. Si está prestado, ofrece lista de espera."""
        libro = self.buscar_libro_por_isbn(isbn)
        usuario = self.buscar_usuario_por_id(id_usuario)

        if not libro:
            print("❌ Libro no encontrado.")
            return False
        if not usuario:
            print("❌ Usuario no encontrado.")
            return False

        # Evitar que el mismo usuario pida el mismo libro dos veces
        if isbn in usuario.libros_prestados:
            print("ℹ️ El usuario ya tiene prestado ese libro.")
            return False

        if libro.estado == "prestado":
            print(f"⚠️ El libro '{libro.titulo}' ya está prestado.")
            if preguntar_lista_espera:
                res = input(f"{usuario.nombre}, ¿deseas entrar a la lista de espera para '{libro.titulo}'? (1 Sí / 2 No): ").strip()
                if res == "1":
                    # evitar duplicados en la lista de espera para el mismo usuario
                    if any(u.id_usuario == usuario.id_usuario for u in libro.lista_espera):
                        print("ℹ️ Ya estás en la lista de espera para este libro.")
                        return False
                    libro.lista_espera.append(usuario)
                    print(f"📋 {usuario.nombre} agregado a la lista de espera para '{libro.titulo}'.")
                    return True
            return False

        # Prestar cuando está disponible
        libro.estado = "prestado"
        usuario.libros_prestados.append(libro.isbn)
        print(f"📚 Libro '{libro.titulo}' prestado a {usuario.nombre}.")
        return True

    def devolver_libro(self, isbn, id_usuario):
        """Registra la devolución; si hay lista de espera, lo presta al siguiente."""
        libro = self.buscar_libro_por_isbn(isbn)
        usuario = self.buscar_usuario_por_id(id_usuario)

        if not libro:
            print("❌ Libro no encontrado.")
            return False
        if not usuario:
            print("❌ Usuario no encontrado.")
            return False
        if isbn not in usuario.libros_prestados:
            print("⚠️ El usuario no tiene registrado ese libro como prestado.")
            return False

        # Quitar libro de usuario y marcar disponible
        usuario.libros_prestados.remove(isbn)
        libro.estado = "disponible"
        print(f"✅ {usuario.nombre} devolvió '{libro.titulo}'.")

        # Si hay lista de espera, asignar al siguiente (sin preguntar)
        if libro.lista_espera:
            siguiente = libro.lista_espera.popleft()
            print(f"📢 El libro ahora será prestado automáticamente a {siguiente.nombre} (siguiente en la lista de espera).")
            # Prestar sin preguntar por lista de espera (preguntar=False)
            self.prestar_libro(libro.isbn, siguiente.id_usuario, preguntar_lista_espera=False)

        return True

    # -------------------------
    # Informes auxiliares
    # -------------------------
    def mostrar_libros_prestados_usuario(self, id_usuario):
        usuario = self.buscar_usuario_por_id(id_usuario)
        if not usuario:
            print("❌ Usuario no encontrado.")
            return
        if not usuario.libros_prestados:
            print(f"ℹ️ {usuario.nombre} no tiene libros prestados.")
            return
        print(f"\n--- Libros prestados a {usuario.nombre} ---")
        for isbn in usuario.libros_prestados:
            l = self.buscar_libro_por_isbn(isbn)
            if l:
                print(l)

    def mostrar_lista_espera_libro(self, isbn):
        libro = self.buscar_libro_por_isbn(isbn)
        if not libro:
            print("❌ Libro no encontrado.")
            return
        if not libro.lista_espera:
            print("ℹ️ No hay usuarios en la lista de espera para este libro.")
            return
        print(f"\n--- Lista de espera para '{libro.titulo}' ---")
        for pos, u in enumerate(libro.lista_espera, start=1):
            print(f"{pos}. {u.nombre} (ID: {u.id_usuario})")


# -------------------------
# Menú interactivo (CLI)
# -------------------------
def menu_principal():
    b = Biblioteca()

    while True:
        print("\n=== SISTEMA DE GESTIÓN DE BIBLIOTECA ===")
        print("1. Agregar un nuevo libro")
        print("2. Registrar un nuevo usuario")
        print("3. Prestar un libro")
        print("4. Devolver un libro")
        print("5. Mostrar todos los libros")
        print("6. Mostrar libros disponibles")
        print("7. Mostrar usuarios")
        print("8. Mostrar libros prestados por usuario")
        print("9. Mostrar lista de espera de un libro")
        print("10. Actualizar libro")
        print("11. Eliminar libro")
        print("12. Actualizar usuario")
        print("13. Eliminar usuario")
        print("14. Ejecutar pruebas sencillas (demo)")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            isbn = input("Ingrese ISBN del libro: ").strip()
            titulo = input("Ingrese título del libro: ").strip()
            autor = input("Ingrese autor del libro: ").strip()
            anio = input("Ingrese año de publicación: ").strip()
            b.agregar_libro(isbn, titulo, autor, anio)

        elif opcion == "2":
            id_usuario = input("Ingrese ID del usuario: ").strip()
            nombre = input("Ingrese nombre del usuario: ").strip()
            b.registrar_usuario(id_usuario, nombre)

        elif opcion == "3":
            isbn = input("Ingrese ISBN del libro a prestar: ").strip()
            id_usuario = input("Ingrese ID del usuario: ").strip()
            b.prestar_libro(isbn, id_usuario)

        elif opcion == "4":
            isbn = input("Ingrese ISBN del libro a devolver: ").strip()
            id_usuario = input("Ingrese ID del usuario: ").strip()
            b.devolver_libro(isbn, id_usuario)

        elif opcion == "5":
            b.listar_libros()

        elif opcion == "6":
            b.listar_libros_disponibles()

        elif opcion == "7":
            b.listar_usuarios()

        elif opcion == "8":
            id_usuario = input("Ingrese ID del usuario: ").strip()
            b.mostrar_libros_prestados_usuario(id_usuario)

        elif opcion == "9":
            isbn = input("Ingrese ISBN del libro: ").strip()
            b.mostrar_lista_espera_libro(isbn)

        elif opcion == "10":
            isbn = input("ISBN a actualizar: ").strip()
            nuevo_titulo = input("Nuevo título (enter para omitir): ").strip()
            nuevo_autor = input("Nuevo autor (enter para omitir): ").strip()
            nuevo_anio = input("Nuevo año (enter para omitir): ").strip()
            # pasar None si vacío
            b.actualizar_libro(isbn,
                               nuevo_titulo if nuevo_titulo else None,
                               nuevo_autor if nuevo_autor else None,
                               nuevo_anio if nuevo_anio else None)

        elif opcion == "11":
            isbn = input("ISBN a eliminar: ").strip()
            b.eliminar_libro(isbn)

        elif opcion == "12":
            id_usuario = input("ID usuario a actualizar: ").strip()
            nuevo_nombre = input("Nuevo nombre (enter para omitir): ").strip()
            b.actualizar_usuario(id_usuario, nuevo_nombre if nuevo_nombre else None)

        elif opcion == "13":
            id_usuario = input("ID usuario a eliminar: ").strip()
            b.eliminar_usuario(id_usuario)

        elif opcion == "14":
            print("\n🔎 Ejecutando pruebas sencillas...")
            pruebas_sencillas()
            print("🔎 Fin pruebas sencillas.")

        elif opcion == "0":
            print("👋 Saliendo del sistema. ¡Hasta pronto!")
            break

        else:
            print("❌ Opción no válida. Intente de nuevo.")


# -------------------------
# Pruebas sencillas / demo
# -------------------------
def pruebas_sencillas():
    """Realiza 4 acciones: crear libro, registrar usuario, prestar y devolver (muestra salidas)."""
    demo = Biblioteca()
    print("\n[PRUEBA] Agregar libro de ejemplo")
    demo.agregar_libro("L001", "Cien años de soledad", "Gabriel García Márquez", 1967)

    print("\n[PRUEBA] Registrar usuario de ejemplo")
    demo.registrar_usuario("U001", "Laura Torres")

    print("\n[PRUEBA] Prestar libro a usuario")
    # Prestar sin preguntar por lista (funciona porque libro está disponible)
    demo.prestar_libro("L001", "U001", preguntar_lista_espera=False)

    print("\n[PRUEBA] Mostrar libros prestados por usuario")
    demo.mostrar_libros_prestados_usuario("U001")

    print("\n[PRUEBA] Devolver libro")
    demo.devolver_libro("L001", "U001")

    print("\n[PRUEBA] Ver catálogo final")
    demo.listar_libros()

    # Retornar el objeto demo por si alguien importa esta función y desea inspeccionarlo
    return demo


# -------------------------
# Punto de entrada
# -------------------------
if __name__ == "__main__":
    # Permite ejecutar pruebas con: python biblioteca.py test
    if len(sys.argv) > 1 and sys.argv[1].lower() in ("test", "--test"):
        pruebas_sencillas()
    else:
        menu_principal()
