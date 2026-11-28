"""Catálogo de libros en SQLite."""

import argparse
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def texto(valor):
    limpio = valor.strip()
    if not limpio:
        raise argparse.ArgumentTypeError("Escribe al menos un carácter visible.")
    return limpio


def registrar(conexion, args):
    cursor = conexion.execute("INSERT INTO libros (titulo, autor) VALUES (?, ?)",
                              (args.titulo, args.autor))
    print(f"Libro registrado con ID {cursor.lastrowid}.")


def mostrar_libros(filas):
    encontrados = False
    for identificador, titulo, autor in filas:
        print(f"{identificador} | {titulo} | {autor}")
        encontrados = True
    return encontrados


def consultar(conexion, args):
    if args.id is None:
        filas = conexion.execute("SELECT id, titulo, autor FROM libros ORDER BY id")
        if not mostrar_libros(filas):
            print("El catálogo está vacío.")
    else:
        filas = conexion.execute("SELECT id, titulo, autor FROM libros WHERE id = ?", (args.id,))
        if not mostrar_libros(filas):
            raise ValueError(f"No existe un libro con ID {args.id}.")


def editar(conexion, args):
    if args.titulo is None and args.autor is None:
        raise ValueError("Indica --titulo, --autor o ambos.")
    cursor = conexion.execute("""
        UPDATE libros SET titulo = COALESCE(?, titulo), autor = COALESCE(?, autor)
        WHERE id = ?
    """, (args.titulo, args.autor, args.id))
    if cursor.rowcount == 0:
        raise ValueError(f"No existe un libro con ID {args.id}.")
    print(f"Libro {args.id} actualizado.")


def eliminar(conexion, args):
    cursor = conexion.execute("DELETE FROM libros WHERE id = ?", (args.id,))
    if cursor.rowcount == 0:
        raise ValueError(f"No existe un libro con ID {args.id}.")
    print(f"Libro {args.id} eliminado.")


def buscar(conexion, args):
    conexion.create_function("plegar", 1, str.casefold)
    filas = conexion.execute("""
        SELECT id, titulo, autor FROM libros
        WHERE instr(plegar(titulo), ?) > 0 OR instr(plegar(autor), ?) > 0
        ORDER BY id
    """, (args.termino.casefold(), args.termino.casefold()))
    if not mostrar_libros(filas):
        print("No se encontraron coincidencias.")


def crear_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(__file__).with_name("catalogo.sqlite3"),
                        help="Ruta del archivo SQLite.")
    comandos = parser.add_subparsers(dest="comando", required=True)
    crear = comandos.add_parser("crear", help="Registrar un libro.")
    crear.add_argument("titulo", type=texto)
    crear.add_argument("autor", type=texto)
    crear.set_defaults(ejecutar=registrar)
    listar = comandos.add_parser("listar", help="Ver el catálogo o consultar un ID.")
    listar.add_argument("id", nargs="?", type=int)
    listar.set_defaults(ejecutar=consultar)
    modificar = comandos.add_parser("editar", help="Cambiar el título, el autor o ambos.")
    modificar.add_argument("id", type=int)
    modificar.add_argument("--titulo", type=texto)
    modificar.add_argument("--autor", type=texto)
    modificar.set_defaults(ejecutar=editar)
    borrar = comandos.add_parser("eliminar", help="Eliminar definitivamente el libro indicado.")
    borrar.add_argument("id", type=int)
    borrar.set_defaults(ejecutar=eliminar)
    busqueda = comandos.add_parser("buscar", help="Buscar texto en el título o el autor.")
    busqueda.add_argument("termino", type=texto)
    busqueda.set_defaults(ejecutar=buscar)
    return parser


def main():
    args = crear_parser().parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as conexion, conexion:
            conexion.execute("""
                CREATE TABLE IF NOT EXISTS libros (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titulo TEXT NOT NULL CHECK(length(trim(titulo)) > 0),
                    autor TEXT NOT NULL CHECK(length(trim(autor)) > 0)
                )
            """)
            args.ejecutar(conexion, args)
    except (sqlite3.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
