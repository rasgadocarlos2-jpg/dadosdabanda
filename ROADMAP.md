# Roadmap de dados

O que falta ao Dados da Banda, por ordem de impacto e de facilidade. "A verificar" quer dizer que ainda não confirmámos que a fonte publica num formato que se possa ler.

## Prioridade 1: os documentos já estão no catálogo

- [x] **Execução do OGE por província**: Conta Geral do Estado, Anexo 12 (2023 e 2024), na página Províncias; a de 2025 deixou de trazer este anexo
- [ ] **Orçamento por província, 2013 a 2025**: MINFIN, "Resumo da Despesa por Local" de cada OGE (hoje só 2027)
- [ ] **Histórico do emprego 2019–2026**: INE, Inquérito ao Emprego em Angola (cerca de 25 trimestres em PDF)
- [ ] **Eleições 2008, 2012 e 2017 completas e por província**: CNE

## Prioridade 2: fontes oficiais conhecidas, falta o recolector

- [ ] **Produção de petróleo mensal**: ANPG e MINFIN (a verificar se há série mensal)
- [ ] **Títulos do Tesouro nos balanços dos bancos**: BNA, relatórios de estabilidade financeira (mede o crowding out)
- [ ] **Receitas fiscais por imposto**: AGT e MINFIN, Conta Geral do Estado, Anexos 6, 7 e 9 (a verificar)
- [ ] **Preços dos bens básicos**: INE (a verificar se publica preços médios por produto)
- [ ] **PIB trimestral**: INE, Contas Nacionais (no catálogo); hoje o PIB é anual, do Banco Mundial
- [ ] **Pobreza actualizada**: INE, Pobreza Multidimensional 2023–2024 (no catálogo); hoje é de 2018
- [ ] **OGE 2027**: confirmar os valores com a Lei publicada no Diário da República
- [ ] **Taxa do BNA**: actualizar depois de cada Comité de Política Monetária (próximo: 14 e 15 de Janeiro de 2027)
- [ ] **Emprego do INE**: automatizar como a inflação (o Excel do IEA também está no catálogo)

## Prioridade 3: dados sociais por província

- [ ] **Escolas, professores e alunos por província**: Ministério da Educação (a verificar)
- [ ] **Malária e vacinas por província**: Ministério da Saúde (a verificar)
- [ ] **Kwenda: famílias e pagamentos por província**: FAS e Banco Mundial

## Melhorias no site

- [ ] Ligar mais séries às colecções de documentos em `scripts/vigiar.py`, para apanhar mais atrasos
- [ ] Página de metas: cada meta ligada à série que a mede
- [ ] Página por província com tudo o que há de cada uma

## Feito

- [x] Gráficos para incorporar (`embed.html`)
- [x] Estado das fontes e alertas semanais (`scripts/vigiar.py`, `estado.html`)
- [x] Inflação do INE até Novembro de 2026, agora actualizada sozinha pelo robô semanal
- [x] Página inicial com a inflação do INE em vez da do Banco Mundial
- [x] Robô sem falsos alarmes: eleições de 5 em 5 anos, colecções com publicações recentes, BNA com novo ritmo semestral
- [x] Emprego trimestral do INE (IV trim. 2025 a III trim. 2026)
- [x] Eleições gerais de 2022 (`eleicoes.html`)
