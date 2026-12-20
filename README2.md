Cada push a main dispara el armado y la publicación, igual que si editaras desde la web.

Una sola vez:
bash

git clone https://github.com/chernolabs/chernolabs.github.io
cd chernolabs.github.io
pip install -r requirements.txt    # solo si querés previsualizar

Cada vez que actualices:
bash

git pull                     # trae lo que otros hayan cambiado desde la web
# editá los archivos de contenido/ (o subí fotos a fotos/)
python build.py              # opcional: revisa errores y arma _site/
# abrí _site/index.html en el navegador para ver cómo queda
git add contenido fotos
git commit -m "Agrega publicación 2027"
git push

Algunas cosas a tener en cuenta:

    Probá antes de subir: python build.py hace los mismos controles que GitHub. Si te avisa un error, corregilo antes del push y te ahorrás un intento fallido en Actions.
    La carpeta _site/ no se sube, porque está en .gitignore. El sitio lo vuelve a armar GitHub con cada push.
    Si igual se sube algo con errores, el sitio sigue mostrando la versión anterior hasta que lo corrijas.
    Si alguien más edita, empezá siempre con git pull para no generar conflictos con cambios hechos desde la web.

