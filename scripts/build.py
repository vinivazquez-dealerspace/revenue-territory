#!/usr/bin/env python3
"""
Injeta src/data.json (e, quando integrado, data/responsaveis_territorios.json)
no template src/cockpit_template.html e gera o arquivo final em dist/.

Uso:
    python scripts/build.py [nome_do_arquivo_de_saida.html]
"""
import sys, os, datetime

OUT = sys.argv[1] if len(sys.argv) > 1 else "DealerSpace_Cockpit_Territorio.html"

html = open("src/cockpit_template.html", encoding="utf-8").read()
data = open("src/data.json", encoding="utf-8").read()

if "__DATA__" not in html:
    sys.exit("ERRO: placeholder __DATA__ não encontrado no template.")

html = html.replace("__DATA__", data)

# Placeholder opcional para a relação de responsáveis (ver backlog no CLAUDE.md)
if "__RESP__" in html:
    resp = open("data/responsaveis_territorios.json", encoding="utf-8").read()
    html = html.replace("__RESP__", resp)

os.makedirs("dist", exist_ok=True)
path = os.path.join("dist", OUT)
open(path, "w", encoding="utf-8").write(html)
print(f"OK: {path} ({os.path.getsize(path)//1024} KB) — gerado em {datetime.date.today().isoformat()}")
