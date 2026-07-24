#!/usr/bin/env python3
"""
Extrai a aba DB-Territorios da Base Oficial de Territórios (xlsx) para src/data.json.

Uso:
    python scripts/extrair_base.py data/<Base_Oficial_Territorios>.xlsx

Saída: src/data.json (array compacto consumido pelo template HTML).

Regras de compactação (para manter o HTML final leve):
- Clientes  (cl=true):  carregam `mrr` por produto, flags `tem`, e TAMs de gap (tch/tcp/tfi).
- Não-clientes (cl=false): carregam `tpp` = TAM por produto (white-space de novas logos).
- Campos vazios/zero são omitidos.
"""
import sys, json
import pandas as pd

SHEET = "DB-Territorios"

# Cesar foi demitido em 2026. Bases xlsx anteriores ainda podem referenciá-lo
# como diretor — remapeamos para Brandão/Varela por território.
BRANDAO_TERRS = {"T1", "T2", "T4"}

def remap_diretor(d, t):
    if d == "Cesar":
        return "Brandão" if t in BRANDAO_TERRS else "Varela"
    return d

def tv(r, col):
    v = pd.to_numeric(r[col], errors="coerce")
    return 0 if pd.isna(v) else round(float(v))

def main(path):
    df = pd.read_excel(path, sheet_name=SHEET)
    rows = []
    for _, r in df.iterrows():
        grupo = r["Grupo"]
        if pd.isna(grupo) or str(grupo).strip() == "":
            continue
        terr = r["Territory"] if pd.notna(r["Territory"]) else "Sem território"
        cl = str(r["Já é cliente?"]).strip() == "Sim"
        row = {
            "g": str(grupo).strip(),
            "a": str(r["Acc Type"]).strip() if pd.notna(r["Acc Type"]) else "",
            "uf": str(r["Estado Matriz"]).strip() if pd.notna(r["Estado Matriz"]) else "",
            "ci": str(r["Cidade"]).strip() if pd.notna(r["Cidade"]) else "",
            "t": str(terr),
            "d": remap_diretor(str(r["Diretor"]).strip() if pd.notna(r["Diretor"]) else "", str(terr)),
            "cl": cl,
            "ms": tv(r, "MRR Subscription"),
            "tam": tv(r, "TAM \nSubscription"),
            "ps": str(r["Politicamente sensível"]).strip() == "Sim",
        }
        pv = pd.to_numeric(r["# PdVs totais do grupo"], errors="coerce")
        mc = pd.to_numeric(r["# Marcas totais do grupo"], errors="coerce")
        if pd.notna(pv) and pv > 0: row["pv"] = int(pv)
        if pd.notna(mc) and mc > 0: row["mc"] = int(mc)
        mk = r["Mercado (Motos, Carros, Caminhões, Ônibus, Máquinas agrícolas)"]
        if pd.notna(mk): row["mk"] = str(mk).strip()

        if cl:
            row["mrr"] = {
                "sites": tv(r, "MRR Sites"), "crmv": tv(r, "MRR CRM V"),
                "crmp": tv(r, "MRR CRM P"), "chat": tv(r, "MRR CHAT"),
                "fi": tv(r, "MRR F&I"), "ai": tv(r, "MRR AI"),
            }
            row["tem"] = {
                "sites": str(r["Tem Sites contratado?"]).strip() == "Sim",
                "crmv":  str(r["Tem CRM Vendas contratado?"]).strip() == "Sim",
                "crmp":  str(r["Tem CRM Pós contratado?"]).strip() == "Sim",
                "chat":  str(r["Tem Chat contratado?"]).strip() == "Sim",
                "fi":    str(r["Tem F&I contratado?"]).strip() == "Sim",
                "ai":    str(r["Tem IA contratado?"]).strip() == "Sim",
            }
            for key, col in [("tch", "TAM \nCHAT"), ("tcp", "TAM \nCRM P"), ("tfi", "TAM \nF&I")]:
                v = tv(r, col)
                if v: row[key] = v
        else:
            tpp = {}
            for key, col in [("sites", "TAM \nSites"), ("crmv", "TAM \nCRM V"),
                             ("crmp", "TAM \nCRM P"), ("chat", "TAM \nCHAT"),
                             ("fi", "TAM \nF&I"), ("ai", "TAM \nAI")]:
                v = tv(r, col)
                if v: tpp[key] = v
            if tpp: row["tpp"] = tpp

        for k in list(row.keys()):
            if row[k] == "":
                del row[k]
        rows.append(row)

    with open("src/data.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))

    clientes = sum(1 for r in rows if r["cl"])
    mrr = sum(r["ms"] for r in rows if r["cl"])
    print(f"OK: {len(rows)} grupos | {clientes} clientes | MRR total R$ {mrr:,.0f}".replace(",", "."))
    print("Saída: src/data.json — agora rode: python scripts/build.py")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: python scripts/extrair_base.py <caminho_da_base.xlsx>")
    main(sys.argv[1])
