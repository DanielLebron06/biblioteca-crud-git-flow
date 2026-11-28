# Catálogo de biblioteca

Aplicación de consola para administrar un catálogo de libros. Guarda los datos en SQLite y utiliza únicamente la biblioteca estándar de Python 3.10 o posterior.

Desde la carpeta del proyecto, ejecuta `python biblioteca.py --help`. En Windows también puedes usar `py`. La base se crea automáticamente junto al programa cuando ejecutas un comando. Para trabajar con otro archivo, indica su ruta antes del comando mediante `--db`.

## Flujo de la práctica

Cada función tiene su propia rama `feature/`. La práctica pide abrir desde esa misma rama un pull request a `dev` para desarrollo, uno a `qa` para pruebas y otro a `main` para la versión de entrega.

## Registrar un libro

`python biblioteca.py crear "La mañosa" "Juan Bosch"` muestra el ID asignado. Usa ese número para consultar, editar o eliminar el registro.

## Consultar el catálogo

`python biblioteca.py listar` muestra todos los libros por orden de registro. Para ver uno solo, usa su identificador, por ejemplo `python biblioteca.py listar 1`.

## Editar un libro

`python biblioteca.py editar 1 --titulo "La Mañosa"` cambia solo el título. La opción `--autor` permite corregir el autor en la misma operación.

## Eliminar un libro

Consulta el ID con `listar` y ejecuta `python biblioteca.py eliminar 1` para eliminar ese registro.

## Buscar

`python biblioteca.py buscar "bosch"` encuentra coincidencias parciales en el título y en el autor. La búsqueda admite mayúsculas y minúsculas y conserva los acentos.
