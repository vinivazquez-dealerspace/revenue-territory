# Cockpit de Território — DealerSpace

BI de cobertura de território para o time comercial (BDs, DSMs e TAMs). Corrige um dos pontos mais críticos levantados nas entrevistas com o time: a falta de um repositório único para visualizar contas, MRR, penetração de produtos e oportunidades para planejamento de cobertura.

Estado atual: **protótipo v2 funcional** — arquivo HTML único, sem backend, alimentado pela Base Oficial de Territórios (xlsx). Este repositório é o ponto de partida para continuar o desenvolvimento no Claude Code.

---

## Arquitetura

```
cockpit-territorio/
├── CLAUDE.md                          ← este arquivo (contexto + regras + backlog)
├── data/
│   ├── responsaveis_territorios.json  ← de-para rep × território × cargo (BD/DSM/TAM/VSAM)
│   └── <Base_Oficial_Territorios>.xlsx  (colocar aqui — não versionar, contém dados sensíveis)
├── scripts/
│   ├── extrair_base.py                ← xlsx (aba DB-Territorios) → src/data.json
│   └── build.py                       ← injeta data.json no template → dist/*.html
├── src/
│   ├── cockpit_template.html          ← template com placeholder __DATA__ (todo o app: CSS+JS)
│   └── data.json                      ← gerado (não editar à mão)
└── dist/
    └── DealerSpace_Cockpit_Territorio_v2.html  ← build atual, pronto para distribuir
```

Pipeline de atualização mensal:
```bash
python scripts/extrair_base.py data/<base_do_mes>.xlsx
python scripts/build.py DealerSpace_Cockpit_Territorio_<AAAAMM>.html
```

Decisão de design: **arquivo HTML único e offline** — o time abre no navegador sem servidor, sem login, sem instalação. Toda evolução deve preservar isso até a migração para o DSM dashboard (Julio).

---

## As três visões (personas)

Cada persona responde a uma pergunta de cobertura diferente:

| Visão | Pergunta | Blocos |
|---|---|---|
| **DSM · Gestão** | "Como está meu território e onde está o risco?" | KPIs · penetração por produto · concentração top-10 · **carteira completa** (MRR selecionável + prioridade editável) · alertas |
| **TAM · Carteira** | "Quais contas atacar e com qual produto?" | KPIs · carteira com cross-sell (MRR selecionável + prioridade editável) · **white-space de novas logos** (Opp por produto) |
| **BD · Prospecção** | "Quais logos abrir primeiro?" | KPIs · white-space de novas logos (Opp por produto) · cross-sell na base (abre filtrado em contas com gaps) |

Filtros globais (Território, Diretor, Acc Type, UF, busca) valem nas três visões. Tabelas: ordenáveis por clique no cabeçalho, paginadas (100 + "mostrar mais"), com export CSV por bloco.

---

## Regras de negócio (não alterar sem alinhamento)

1. **Cross-sell só para clientes com CRM Vendas** (`tem.crmv === true`) — é o produto âncora da plataforma.
2. **Gaps avaliados**: CRM Pós, Chat, F&I. Valor do gap = TAM do produto (`tcp`, `tch`, `tfi`).
3. **Score**: `n_gaps*30 + gap_val_tam/1000 + mrr_total/500 + acc_score*10`, com `acc_score = {High:3, Mid:2, Low:1}`.
4. **Prioridade sugerida**: 3 gaps + High/Mid → ALTA · 3 gaps → MÉDIA · 2 gaps + High → ALTA · 2 gaps → MÉDIA · senão BAIXA.
5. **Sequência de venda**: 3 gaps → "CRM Pós → Chat → F&I"; senão, gaps na ordem CRM Pós, Chat, F&I.
6. **Prioridade é editável pelo usuário** (select por linha, compartilhada entre as três visões na sessão). O CSV exporta prioridade sugerida + final + flag "Editada?". *Hoje a edição não persiste entre sessões — ver backlog.*
7. **Acc Type High = destaque visual** (badge âmbar) em listas de prospecção.
8. **Contas politicamente sensíveis** (`ps=true`): badge "PS" vermelho + alerta no DSM — alinhar abordagem antes de qualquer contato.
9. **TAM Subscription** é o proxy de oportunidade para não-clientes.

## Alertas automáticos (visão DSM)

- Concentração top-10 > 50% do MRR → alerta crítico (vermelho); > 35% → atenção (âmbar).
- Penetração de Chat < 15% da base (com ≥10 clientes) → alerta de white-space.
- Presença de contas politicamente sensíveis no recorte → alerta com nomes.

---

## Modelo de dados (src/data.json)

Array de grupos; campos vazios/zero são omitidos para compactação:

```
g   nome do grupo                 ms   MRR Subscription total
a   Acc Type (High/Mid/Low/'')    tam  TAM Subscription
uf  estado matriz                 ps   politicamente sensível (bool)
ci  cidade                        pv   # PdVs
t   território (T0–T5, Velocity, OEM, Sem território)
d   diretor (Varela/Brandão)           mc   # marcas
cl  já é cliente (bool)           mk   mercado

Só clientes (cl=true):
mrr  {sites,crmv,crmp,chat,fi,ai}   MRR por produto
tem  {sites,crmv,crmp,chat,fi,ai}   flags de contratação
tch/tcp/tfi                          TAM dos gaps de cross-sell

Só não-clientes (cl=false):
tpp  {sites,crmv,crmp,chat,fi,ai}   TAM por produto (white-space)
```

Números de referência da base 06/jan/2026: 2.047 grupos · 461 clientes · MRR R$ 2,6 mi · TAM R$ 40,1 mi · 182 contas elegíveis a cross-sell (R$ 4,5 mi de TAM) · 1.586 não-clientes (R$ 22,6 mi de TAM).

## Responsáveis por território (data/responsaveis_territorios.json)

| Cargo | Responsável | Território(s) |
|---|---|---|
| BD  | Ana Cristina Silva de Sousa | T0, T2, T5 |
| BD  | Alexandre Silva Santos | T1, T3, T4 |
| DSM | Raphael Almeida de Oliveira | T0, T3 |
| DSM | Oswair de Andrade Silva | T1 |
| DSM | Fernanda de Souza Valensuela Naimaier | T2 |
| DSM | Ramon Rocha do Nascimento | T4 |
| DSM | Juliana Galassi Bertoti | Velocity |
| DSM | Natália Cristina Dias | T5 (AC, AM, AP, DF, GO, MS, MT, PA, RO, RR, TO) |
| TAM | Marcelo Henrique Goncalves Maciel | T0 e T1 (SP, MG) |
| TAM | Luis Aparecido Ferreira | T2 (PR, SC, RS) |
| TAM | Guilherme Sandrini Cunha | T3 (RJ, ES, DF) |
| TAM | Geraldo Stein da Silveira | T4 (AL, CE, MA, PB, PE, PI, RN, SE, BA) |
| VSAM | Natiara Paulino | Velocity |
| Diretor | Daniel Brandão | T1, T2, T4 |
| Diretor | Varela | T0, T3, T5, Velocity, OEM, Sem território |

> Cesar era o terceiro diretor listado na base histórica — foi demitido em 2026. Ignorar quando aparecer em `data.json`/`dist` gerados de bases anteriores.

Nota: a base xlsx **não tem coluna de rep por conta** — a atribuição é território × cargo. O de-para acima permite derivar "minha carteira" (rep → territórios → contas). O template já tem placeholder opcional `__RESP__` no build.py para injetar este JSON quando o filtro for implementado.

---

## Identidade visual (obrigatória)

Tema escuro DealerSpace: fundo Preto Carvão `#252628` (body `#1D1E20`), acento primário Verde Lima `#C8E551`, secundário Verde Neon `#E0FF74`. Fonte Arial. Assinatura da marca: triângulo 45° verde lima no canto superior esquerdo + linha superior verde lima. Labels de seção: 11px, bold, uppercase, letter-spacing 4px, verde lima. Badges: High = âmbar; PS = vermelho. Risco/alerta: `#F87171` (vermelho) e `#FBBF24` (âmbar).

## Convenções técnicas

- Vanilla JS, zero dependências externas (o arquivo precisa funcionar offline).
- Dois componentes reutilizáveis: `renderClientTable(id)` (carteira, usado em dsm/tam/bd) e `renderWhitespace(id)` (novas logos, usado em tam/bd). Estados por instância em `CT{}` e `WS{}`.
- `PRIO_EDIT{}` é o store de prioridades editadas, compartilhado entre visões.
- CSV: separador `;`, BOM UTF-8 (compatível com Excel BR).
- Sempre escapar strings com `esc()` antes de injetar no DOM (nomes de grupos vêm de planilha).
- Não usar localStorage/sessionStorage enquanto o arquivo puder ser pré-visualizado dentro do Claude.ai (artifacts não suportam). Para persistência local fora desse contexto, avaliar no backlog.

## Limitações conhecidas dos dados

1. **Acc Type vazio em ~75% da base** (1.534 grupos) — limita a priorização de prospecção. Esforço de enriquecimento recomendado.
2. **TAM por produto é proxy uniforme**: nas colunas da base, Sites/CRM V/CRM P/F&I/AI carregam o mesmo valor por grupo; só o TAM Chat tem cálculo próprio. A visão por produto ficará mais discriminante quando o racional for refinado na planilha.
3. **Sem rep por conta** na base — atribuição via de-para território × cargo (acima).
4. **Prioridades editadas não persistem** entre sessões (registro via export CSV).

---

## Backlog priorizado

1. **Filtro "Responsável"** no topo: select de rep (usa `responsaveis_territorios.json`); ao selecionar, aplica os territórios do rep e abre a visão do cargo dele. Injetar via placeholder `__RESP__`.
2. **Persistência das prioridades editadas**: export/import de JSON de edições no próprio app (botão "salvar edições" / "carregar edições"), mantendo o arquivo offline.
3. **Enriquecimento de Acc Type** dos 1.534 grupos sem classificação (fonte: HubSpot / esforço do time).
4. **Incorporar pipeline (HubSpot)**: deals abertos por conta — excluir etapas Ganho/Perdido/Inativo/Estoque e qualquer etapa de Onboarding; sinalizar temperatura "Sem temp" como risco de qualidade.
5. **Incorporar plano de retenção**: flag "conta em retenção" na carteira (badge vermelho) — conta em retenção com objetivo de expansão = prioridade errada.
6. **Histórico mensal**: guardar snapshots de data.json por mês e mostrar variação de MRR/penetração.
7. **Migração para o DSM dashboard (Julio)**: este protótipo é a especificação funcional; as regras de negócio acima são o contrato.
