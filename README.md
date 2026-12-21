# Sitio del Grupo de Biología de Sistemas Integrativa (DF-UBA)

Página del grupo, en castellano e inglés. El contenido vive en archivos de texto (`contenido/*.yml`);
cada vez que se guarda un cambio en GitHub, el sitio se vuelve a armar y se publica solo en GitHub Pages.

## Cómo actualizar el contenido (desde el navegador)

1. Entrá a la carpeta [`contenido/`](contenido/) y abrí el archivo de la sección que quieras cambiar.
2. Tocá el lápiz (**Edit this file**), hacé el cambio y abajo tocá **Commit changes**.
3. En un par de minutos el sitio está actualizado. El avance se ve en la pestaña **Actions**.

Si algo quedó mal escrito, el sitio **no se rompe**: sigue publicada la versión anterior y en **Actions**
aparece una cruz roja con el archivo, la entrada y el campo a corregir.

| Archivo | Sección |
|---|---|
| `grupo.yml` | Nombre, email, textos de la portada y de «Sobre el grupo» |
| `numeros.yml` | Panel «En números» (por ahora no se muestra en el sitio) |
| `lineas.yml` | Líneas de investigación (y sus tarjetas en la portada) |
| `futuro.yml` | Hacia dónde vamos |
| `herramientas.yml` | Herramientas |
| `integrantes.yml` / `ex-integrantes.yml` | Integrantes y «Pasaron por el grupo» |
| `publicaciones.yml` | Publicaciones (se ordenan solas por año) |
| `noticias.yml` | Novedades (las nuevas van arriba; las 3 primeras salen en la portada) |
| `medios.yml` | En los medios |
| `contacto.yml` | Panel de contacto |

### Reglas del formato YAML

- Cada entrada de una lista empieza con `- ` y sus campos van con la **misma sangría** (espacios, no tabulaciones).
- Textos en dos idiomas:
  ```yaml
  titulo:
    es: Regulación del splicing
    en: Splicing regulation
  ```
  Si el texto es igual en ambos idiomas: `revista: Bioinformatics`. Si falta `en`, se usa el castellano.
- Si un texto empieza con un carácter especial (`"`, `'`, `[`, `{`, `*`, `&`, `@`, `#`) o contiene `: `, ponelo entre comillas.

### Ejemplos

Una publicación nueva (en `publicaciones.yml`, en cualquier lugar de la lista):
```yaml
- anio: 2027
  titulo: Título del artículo en inglés
  autores: Apellido A, Apellido B, Chernomoretz A
  revista: Nombre de la revista
  ref: 12(3):e456
  doi: 10.xxxx/xxxxx
```

Una novedad (en `noticias.yml`, **arriba de todo**):
```yaml
- fecha: 2027-03
  tipo:
    es: Publicación
    en: Paper
  titulo:
    es: Título de la novedad
    en: News title
  texto:
    es: Dos o tres líneas.
    en: Two or three lines.
  url: ''
```

Una foto: subila a la carpeta `fotos/` (**Add file → Upload files**) y en `integrantes.yml` poné `foto: fotos/nombre.jpg`.

## Ver los cambios antes de publicarlos

Para que alguien revise antes de que se publique, al guardar elegí **Create a new branch… and start a pull request**.
GitHub arma el sitio para comprobar que no haya errores; al aceptar la propuesta (*Merge*), se publica.

## Trabajar en la computadora (opcional)

```bash
pip install -r requirements.txt
python build.py        # escribe _site/index.html
```

## Diseño

`plantilla/index.html` (estructura) y `plantilla/estilos.css` (colores, tipografías, márgenes) siguen las pautas
de diseño del sitio del Departamento. Para actualizar el contenido no hace falta tocarlos.

## Puesta en marcha (una sola vez)

En el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
La dirección del sitio aparece en esa misma página; es la que hay que pasar al Departamento para enlazarla desde df.uba.ar.

## Publicación en el servidor del DF

Además de GitHub Pages, cada cambio en `main` deja el sitio ya armado (solo HTML, CSS y fotos, sin los `.yml`)
en la rama [`publicado`](../../tree/publicado). El servidor del DF sirve esa rama y la actualiza solo:

```bash
# una sola vez, en la carpeta que sirve Apache:
git clone --branch publicado --single-branch https://github.com/chernolabs/chernolabs.github.io.git /var/www/<carpeta>
# en el cron (cada 10 minutos):
*/10 * * * * cd /var/www/<carpeta> && git fetch -q origin publicado && git reset -q --hard origin/publicado
```

Se usa `fetch` + `reset --hard` (no `pull`) porque la rama se reescribe en cada publicación.
Conviene que Apache no sirva la carpeta `.git`: `RedirectMatch 404 /\.git`.
