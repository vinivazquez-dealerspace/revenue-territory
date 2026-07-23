# Cockpit de Território — DealerSpace

Protótipo de BI de cobertura de território (BDs, DSMs, TAMs). Leia o **CLAUDE.md** para contexto completo, regras de negócio e backlog.

## Início rápido

```bash
# 1. Coloque a Base Oficial de Territórios (xlsx) em data/
# 2. Extraia os dados
python scripts/extrair_base.py data/<base>.xlsx
# 3. Gere o HTML final
python scripts/build.py
# 4. Abra dist/DealerSpace_Cockpit_Territorio.html no navegador
```

Requisitos: Python 3 + pandas + openpyxl (`pip install pandas openpyxl`).
