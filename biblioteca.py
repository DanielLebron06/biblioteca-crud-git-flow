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


def crear_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(__file__).with_name("catalogo.sqlite3"),
                        help="Ruta del archivo SQLite.")
    comandos = parser.add_subparsers(dest="comando", required=True)
    crear = comandos.add_parser("crear", help="Registrar un libro.")
    crear.add_argument("titulo", type=texto)
    crear.add_argument("autor", type=texto)
    crear.set_defaults(ejecutar=registrar)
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
