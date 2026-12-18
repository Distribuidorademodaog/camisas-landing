# -*- coding: utf-8 -*-
"""
paquetecompleto.com.co esta suspendido (DNS en ns1.dns-suspended.com): las
imagenes, el webhook de pedidos/leads y el de atribucion de ~100 paginas
apuntaban a media./n8n./pedidos.paquetecompleto.com.co y no resolvian.
index.html ya usaba los equivalentes en camisascolombia.com (migracion del
8-dic); esto aplica el mismo mapeo al resto -- 2026-12-17.

Uso:  python migrar_dominio_suspendido_2026_12_17.py [--dry-run]
"""
import io
import re
import subprocess
import sys

PAT = re.compile(r"\b(media|n8n|pedidos)\.paquetecompleto\.com\.co")


def main():
    dry = "--dry-run" in sys.argv
    archivos = subprocess.check_output(["git", "ls-files"], encoding="utf-8").split("\n")
    tot = n_arch = 0
    for f in archivos:
        if not f or f.endswith(".py") or not f.endswith((".html", ".json", ".xml", ".txt", ".js")):
            continue
        h = io.open(f, encoding="utf-8", newline="").read()
        h2, n = PAT.subn(r"\1.camisascolombia.com", h)
        if n:
            tot += n; n_arch += 1
            if not dry:
                io.open(f, "w", encoding="utf-8", newline="").write(h2)
    print("archivos: %d   reemplazos: %d   %s" % (n_arch, tot, "(DRY-RUN)" if dry else "aplicado"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
