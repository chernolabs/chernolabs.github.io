#!/usr/bin/env python3
"""Arma el sitio: lee contenido/*.yml, revisa que esté completo y escribe _site/.

Uso:  pip install -r requirements.txt  &&  python build.py
Después abrí _site/index.html en el navegador.
"""
import hashlib, re, shutil, sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "_site"
NAV = [("inicio", {"es": "Inicio", "en": "Home"}), ("novedades", {"es": "Novedades", "en": "News"}),
       ("lineas", {"es": "Investigación", "en": "Research"}), ("integrantes", {"es": "Integrantes", "en": "People"}),
       ("publicaciones", {"es": "Publicaciones", "en": "Publications"}), ("herramientas", {"es": "Herramientas", "en": "Tools"}),
       ("contacto", {"es": "Contacto", "en": "Contact"})]
MESES = {"es": "ene feb mar abr may jun jul ago sep oct nov dic".split(), "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()}

errores = []

def leer(nombre):
    ruta = RAIZ / "contenido" / nombre
    try:
        return yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        donde = f", línea {m.line + 1}" if m else ""
        errores.append(f"contenido/{nombre}{donde}: el archivo está mal escrito ({getattr(e, 'problem', e)}). "
                       "Revisá la sangría (espacios al principio) y las comillas.")
        return None

def pedir(lista, archivo, campos):
    """Revisa que cada entrada tenga los campos obligatorios."""
    for i, x in enumerate(lista or [], 1):
        if not isinstance(x, dict):
            errores.append(f"contenido/{archivo}, entrada {i}: no tiene el formato esperado (campo: valor).")
            continue
        for c in campos:
            if x.get(c) in (None, ""):
                nombre = x.get("titulo") or x.get("nombre") or ""
                if isinstance(nombre, dict):
                    nombre = nombre.get("es", "")
                errores.append(f"contenido/{archivo}, entrada {i} ({str(nombre)[:40]}): falta «{c}».")

def es(x): return x.get("es", x.get("en", "")) if isinstance(x, dict) else ("" if x is None else str(x))
def en(x): return (x.get("en") or x.get("es", "")) if isinstance(x, dict) else ("" if x is None else str(x))

def bilingue(x):
    a, z = es(x), en(x)
    if a == z:
        return escape(a)
    return Markup(f'<span class="es" lang="es">{escape(a)}</span><span class="en" lang="en">{escape(z)}</span>')

def iniciales(n):
    p = str(n).split()
    return (p[0][0] + p[-1][0]).upper()

def main():
    d = {k: leer(f"{k.replace('_', '-')}.yml") for k in
         ["grupo", "numeros", "lineas", "futuro", "herramientas", "integrantes", "ex_integrantes", "publicaciones", "noticias", "medios", "contacto"]}
    if errores:
        fin()
    g = d["grupo"]
    for c in ["nombre", "email", "heroTexto", "intro", "autorPrincipal"]:
        if not g.get(c):
            errores.append(f"contenido/grupo.yml: falta «{c}».")
    pedir(d["lineas"]["lineas"], "lineas.yml", ["titulo", "presentacion"])
    pedir(d["futuro"]["objetivos"], "futuro.yml", ["titulo", "texto"])
    pedir(d["herramientas"], "herramientas.yml", ["nombre", "descripcion"])
    pedir(d["integrantes"], "integrantes.yml", ["nombre", "rol"])
    pedir(d["ex_integrantes"], "ex-integrantes.yml", ["nombre", "rol", "periodo"])
    pedir(d["publicaciones"]["publicaciones"], "publicaciones.yml", ["anio", "titulo", "autores", "revista"])
    pedir(d["noticias"], "noticias.yml", ["fecha", "titulo", "texto"])
    pedir(d["medios"], "medios.yml", ["fuente", "titulo"])

    pubs = d["publicaciones"]["publicaciones"] or []
    # Un trabajo se identifica por su DOI o, si no tiene (p. ej. actas en OpenReview), por su url.
    por_doi = {str(p.get(k)).lower(): p for p in pubs if isinstance(p, dict) for k in ("doi", "url") if p.get(k)}
    for l in d["lineas"]["lineas"] or []:
        for doi in l.get("trabajos") or []:
            if str(doi).lower() not in por_doi:
                errores.append(f"contenido/lineas.yml ({es(l.get('titulo'))[:40]}): el DOI o url {doi} no está en publicaciones.yml.")
    for m in d["integrantes"] or []:
        if m.get("foto") and not (RAIZ / m["foto"]).exists():
            errores.append(f"contenido/integrantes.yml ({m.get('nombre')}): no encuentro la foto {m['foto']}.")
    if errores:
        fin()

    resaltar = g.get("resaltarAutores") or []
    def negritas(s):
        s = str(escape(s))
        for m in resaltar:
            s = re.sub(r"(^|, |… |\(incl\. )(" + re.escape(str(escape(m))) + r")(?=,|\)|$)", r"\1<b>\2</b>", s)
        return Markup(s)
    def autores(a):
        a = str(a)
        p = [x.strip() for x in a.split(",")]
        if "et al." in a or len(p) <= 4:
            return negritas(a)
        cola = g["autorPrincipal"] if g["autorPrincipal"] in p[3:] else p[-1]
        return negritas(", ".join(p[:3]) + ", … " + cola)
    def fecha(f):
        m = re.match(r"^(\d{4})-(\d{1,2})", str(f))
        if not m:
            return escape(str(f))
        i = int(m.group(2)) - 1
        return bilingue({"es": f"{MESES['es'][i]} {m.group(1)}", "en": f"{MESES['en'][i]} {m.group(1)}"})

    env = Environment(loader=FileSystemLoader(RAIZ / "plantilla"), autoescape=True)
    env.filters.update(b=bilingue, es=es, en=en, ini=iniciales, autores=autores, fecha=fecha,
                       pubs=lambda dois: [por_doi[str(x).lower()] for x in (dois or []) if str(x).lower() in por_doi])
    # La versión de la hoja de estilos cambia cuando cambia su contenido: así el navegador no usa una copia vieja.
    css_v = hashlib.sha1((RAIZ / "plantilla" / "estilos.css").read_bytes()).hexdigest()[:8]
    html = env.get_template("index.html").render(NAV=NAV, CSS_V=css_v, **d)

    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    SALIDA.mkdir()
    (SALIDA / "index.html").write_text(html, encoding="utf-8")
    shutil.copy(RAIZ / "plantilla" / "estilos.css", SALIDA / "estilos.css")
    if (RAIZ / "fotos").exists():
        shutil.copytree(RAIZ / "fotos", SALIDA / "fotos")
    print(f"Listo: {SALIDA / 'index.html'}  ({len(pubs)} publicaciones, {len(d['noticias'] or [])} novedades)")

def fin():
    print("No se pudo armar el sitio. Corregí lo siguiente y volvé a intentar:\n", file=sys.stderr)
    for e in errores:
        print("  ✗ " + e, file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    main()
