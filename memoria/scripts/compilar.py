#!/usr/bin/env python3
"""
Compila la memoria y deja solo el PDF final.

Uso (desde la raíz del repo):
    python memoria/scripts/compilar.py

- Compila memoria.tex con pdflatex (tres pasadas, para el índice y las referencias).
- El PDF se llama como pide la guía de estilo: empieza por el DNI.
- Borra todos los ficheros auxiliares que genera LaTeX (.aux, .log, .toc, .lof, ...).
- Muestra los errores y las líneas que se salen del margen, si los hay.
"""
import os, subprocess, sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # carpeta memoria/
NOMBRE = '54633901T_48128668H_AR_PracticaFinal'
AUXILIARES = ('.aux', '.log', '.out', '.toc', '.lof', '.lot', '.fls', '.fdb_latexmk',
              '.synctex.gz', '.bbl', '.blg', '.nav', '.snm', '.xdv')


def limpiar():
    for raiz, _, ficheros in os.walk(AQUI):
        for f in ficheros:
            if f.endswith(AUXILIARES):
                os.remove(os.path.join(raiz, f))


def main():
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
    errores, avisos, indefinidas = [], 0, 0
    for _ in range(3):
        subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
                        f'-jobname={NOMBRE}', 'memoria.tex'],
                       cwd=AQUI, capture_output=True, text=True, errors='replace')
    log = os.path.join(AQUI, NOMBRE + '.log')
    if os.path.exists(log):
        texto = open(log, encoding='latin-1').read()
        errores = [l for l in texto.splitlines() if l.startswith('!')]
        avisos = texto.count('Overfull \\hbox')
        indefinidas = texto.count('undefined')
    limpiar()
    if errores:
        print('ERRORES:\n' + '\n'.join(errores[:10]))
        sys.exit(1)
    print(f'PDF: memoria/{NOMBRE}.pdf')
    if avisos: print(f'Aviso: {avisos} líneas se salen del margen')
    if indefinidas: print(f'Aviso: {indefinidas} referencias o citas sin resolver')


if __name__ == '__main__':
    main()
