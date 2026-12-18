"""Registo de todas as fontes de dados sobre Angola (inventário de Dezembro de 2026).

no_site: "sim" quando há séries publicadas (calculado), "documentos" quando só
publicamos a ligação e os documentos, "nao" quando ainda não entrou.
"""

TEMAS = {
    "economia": "Economia", "financas": "Finanças públicas", "orcamento": "Orçamento (OGE)",
    "divida": "Dívida", "moeda": "Moeda e banca", "comercio": "Comércio externo", "petroleo": "Petróleo e recursos",
    "energia": "Energia", "populacao": "População", "pobreza": "Pobreza e desenvolvimento", "saude": "Saúde",
    "educacao": "Educação", "trabalho": "Trabalho", "empresas": "Empresas", "infraestruturas": "Infraestruturas",
    "agricultura": "Agricultura e pescas", "ambiente": "Ambiente e clima", "governacao": "Governação",
    "eleicoes": "Eleições", "ajuda": "Ajuda externa", "precos": "Preços",
}

PUBLICO_AO = "Documento público de entidade angolana, reutilizado com atribuição. Sem licença explícita."
CC_BY = "CC BY 4.0, com citação da fonte."


def f(id, nome, url, area, acesso, licenca=PUBLICO_AO, no_site=None, notas=None):
    return {"id": id, "nome": nome, "url": url, "area": area, "acesso": acesso, "licenca": licenca,
            "no_site": no_site, "notas": notas}


FONTES = [
    # Finanças públicas
    f("minfin", "MINFIN — Orçamento Geral do Estado", "https://www.minfin.gov.ao", "Finanças públicas", "PDF"),
    f("minfin_cge", "MINFIN — Conta Geral do Estado", "https://www.minfin.gov.ao", "Finanças públicas", "PDF"),
    f("minfin_execucao", "MINFIN — Relatórios de execução trimestral do OGE", "https://www.minfin.gov.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("minfin_boletim", "MINFIN — Boletim Estatístico das Operações do Governo", "https://www.minfin.gov.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("ugd", "MINFIN — Unidade de Gestão da Dívida Pública", "https://www.minfin.gov.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("minfin_petroleo", "MINFIN — Receitas petrolíferas", "https://www.minfin.gov.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("agt", "AGT — Administração Geral Tributária", "https://agt.minfin.gov.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("sncp", "SNCP — Serviço Nacional da Contratação Pública", "https://www.minfin.gov.ao", "Finanças públicas", "PDF / portal", no_site="documentos"),
    f("tribunal_contas", "Tribunal de Contas", "https://tcontas.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("igape", "IGAPE — Privatizações (PROPRIV)", "https://www.igape.gov.ao", "Finanças públicas", "PDF / portal", no_site="documentos"),
    f("fsdea", "Fundo Soberano de Angola", "https://www.fundosoberano.ao", "Finanças públicas", "PDF", no_site="documentos"),
    f("irdp", "IRDP — Instituto Regulador dos Derivados do Petróleo", "https://www.irdp.gov.ao", "Finanças públicas", "Comunicados"),
    f("ibp", "International Budget Partnership — Open Budget Survey", "https://internationalbudget.org/open-budget-survey", "Finanças públicas", "PDF / CSV", "Reutilização com citação."),
    f("unicef_oge", "UNICEF Angola — análises do OGE", "https://www.unicef.org/angola/relatorios", "Finanças públicas", "PDF", "Reutilização com citação.", no_site="documentos"),
    f("fmi", "FMI — World Economic Outlook (DataMapper)", "https://www.imf.org/external/datamapper", "Macroeconomia", "API", "Termos do FMI: reutilização com citação."),
    f("wb_ids", "Banco Mundial — International Debt Statistics", "https://www.worldbank.org/en/programs/debt-statistics/ids", "Finanças públicas", "API", CC_BY, no_site="sim"),
    f("bu_china", "Boston University — Chinese Loans to Africa", "https://www.bu.edu/gdp/chinese-loans-to-africa-database/", "Finanças públicas", "CSV", "Reutilização com citação.", no_site="documentos"),
    # Macroeconomia e moeda
    f("bna", "Banco Nacional de Angola", "https://www.bna.ao", "Macroeconomia", "Excel / PDF"),
    f("frankfurter_bna", "Frankfurter · referência BNA", "https://frankfurter.dev/providers/bna/", "Macroeconomia", "API", "Dados do BNA republicados pela Frankfurter (código aberto)."),
    f("ine", "INE Angola", "https://www.ine.gov.ao", "Macroeconomia", "Excel / PDF"),
    f("banco_mundial", "Banco Mundial — World Development Indicators", "https://data.worldbank.org", "Macroeconomia", "API", CC_BY),
    f("wgi", "Banco Mundial — Worldwide Governance Indicators", "https://www.worldbank.org/en/publication/worldwide-governance-indicators", "Governação", "API", CC_BY),
    f("afdb", "Banco Africano de Desenvolvimento — dados de Angola", "https://dataportal.opendataforafrica.org", "Macroeconomia", "Portal / CSV", "Reutilização com citação.", no_site="documentos"),
    f("unctad", "UNCTADstat", "https://unctadstat.unctad.org", "Macroeconomia", "API / CSV", "Reutilização com citação.", no_site="documentos"),
    f("fred", "FRED — Reserva Federal de St. Louis", "https://fred.stlouisfed.org", "Macroeconomia", "API", "Reutilização com citação.", no_site="documentos"),
    # Petróleo, minas, energia
    f("anpg", "ANPG — Agência Nacional de Petróleo, Gás e Biocombustíveis", "https://anpg.co.ao", "Petróleo e energia", "PDF"),
    f("mirempet", "MIREMPET — Ministério dos Recursos Minerais, Petróleo e Gás", "https://mirempet.gov.ao", "Petróleo e energia", "PDF", no_site="documentos"),
    f("sonangol", "Sonangol — Relatório e Contas", "https://www.sonangol.co.ao", "Petróleo e energia", "PDF", no_site="documentos"),
    f("itie", "ITIE / EITI Angola", "https://eiti.org/countries/angola", "Petróleo e energia", "PDF / dados EITI", "Reutilização com citação.", no_site="documentos"),
    f("opep", "OPEP — Annual Statistical Bulletin", "https://asb.opec.org", "Petróleo e energia", "Excel", "Reutilização com citação.", no_site="documentos", notas="Angola saiu da OPEP em 2024."),
    f("our_world_in_data", "Our World in Data", "https://ourworldindata.org", "Vários", "CSV", CC_BY + " Cada série cita a fonte primária."),
    f("eia", "EIA — Administração de Informação Energética dos EUA", "https://www.eia.gov/international/data/country/AGO", "Petróleo e energia", "API", "Domínio público (EUA).", no_site="documentos"),
    f("kimberley", "Endiama / Processo de Kimberley", "https://kimberleyprocessstatistics.org", "Petróleo e energia", "CSV / PDF", "Reutilização com citação.", no_site="documentos"),
    f("ende", "MINEA / ENDE / RNT — electricidade", "https://www.minea.gov.ao", "Petróleo e energia", "PDF", no_site="documentos"),
    f("irsea", "IRSEA — Regulador dos Serviços de Energia e Águas", "https://www.irsea.gov.ao", "Petróleo e energia", "PDF", no_site="documentos"),
    f("irena", "IRENA — Agência Internacional de Energias Renováveis", "https://www.irena.org/Data", "Petróleo e energia", "CSV", "Reutilização com citação.", no_site="documentos"),
    # População e sociedade
    f("ine_censo", "INE — Censo 2024 e Censo 2014", "https://www.ine.gov.ao", "População", "PDF / Excel"),
    f("dhs", "INE / DHS — Inquérito de Indicadores Múltiplos e de Saúde (IIMS)", "https://dhsprogram.com/methodology/survey/survey-display-596.cfm", "População", "PDF; microdados com registo"),
    f("ine_pobreza", "INE — Pobreza multidimensional e IDREA", "https://www.ine.gov.ao", "População", "PDF"),
    f("un_wpp", "ONU — World Population Prospects", "https://population.un.org/wpp/", "População", "CSV / API", "CC BY 3.0 IGO.", no_site="sim", notas="Via Our World in Data."),
    f("pnud", "PNUD — Índice de Desenvolvimento Humano", "https://hdr.undp.org/data-center", "População", "CSV", "Reutilização com citação.", no_site="sim", notas="Via Our World in Data."),
    f("oga", "Observatório de Género de Angola (MASFAMU + INE)", "https://oga.masfamu.gov.ao", "População", "Portal", no_site="documentos"),
    f("afrobarometer", "Afrobarometer", "https://www.afrobarometer.org/countries/angola/", "População", "CSV / SPSS", "Reutilização com citação.", no_site="documentos"),
    f("unhcr", "ACNUR / OIM — refugiados e migração", "https://www.unhcr.org/refugee-statistics/", "População", "API / CSV", CC_BY, no_site="sim", notas="Via Banco Mundial."),
    # Saúde
    f("oms", "OMS — Global Health Observatory", "https://www.who.int/data/gho", "Saúde", "API", "CC BY-NC-SA 3.0 IGO."),
    f("ihme", "IHME — Global Burden of Disease", "https://vizhub.healthdata.org/gbd-results/", "Saúde", "CSV com registo", "Uso não comercial com citação.", no_site="sim", notas="Via Our World in Data."),
    f("unaids", "UNAIDS", "https://aidsinfo.unaids.org", "Saúde", "CSV", "Reutilização com citação.", no_site="sim", notas="Via Banco Mundial."),
    f("map", "Malaria Atlas Project", "https://data.malariaatlas.org", "Saúde", "CSV / mapas", CC_BY, no_site="documentos"),
    f("wuenic", "OMS/UNICEF — cobertura de vacinação (WUENIC)", "https://data.unicef.org/resources/dataset/immunization/", "Saúde", "Excel", "Reutilização com citação.", no_site="sim", notas="Via Banco Mundial e OWID."),
    f("minsa", "MINSA — Ministério da Saúde", "https://minsa.gov.ao", "Saúde", "PDF", no_site="documentos"),
    # Educação
    f("uis", "UNESCO — Instituto de Estatística (UIS)", "https://uis.unesco.org", "Educação", "API", CC_BY, no_site="sim", notas="Via Banco Mundial."),
    f("med", "Ministério da Educação", "https://med.gov.ao", "Educação", "PDF", no_site="documentos"),
    f("mescti", "MESCTI — Ensino Superior", "https://mescti.gov.ao", "Educação", "PDF", no_site="documentos"),
    # Trabalho
    f("ine_emprego", "INE — Inquérito ao Emprego", "https://www.ine.gov.ao", "Trabalho", "PDF / Excel", no_site="documentos"),
    f("oit", "OIT — ILOSTAT", "https://ilostat.ilo.org", "Trabalho", "API", CC_BY),
    # Comércio, empresas, banca
    f("comtrade", "ONU — UN Comtrade", "https://comtradeplus.un.org", "Comércio e empresas", "API com chave", "Reutilização com citação.", no_site="documentos"),
    f("atlas", "Harvard — Atlas of Economic Complexity", "https://atlas.hks.harvard.edu/countries/24", "Comércio e empresas", "CSV", CC_BY, no_site="documentos"),
    f("itc", "ITC Trade Map / WITS", "https://wits.worldbank.org/CountryProfile/en/AGO", "Comércio e empresas", "Portal", "Reutilização com citação.", no_site="documentos"),
    f("wb_empresas", "Banco Mundial — Enterprise Surveys e B-READY", "https://www.enterprisesurveys.org", "Comércio e empresas", "CSV", CC_BY, no_site="sim", notas="Via Banco Mundial."),
    f("findex", "Banco Mundial — Global Findex", "https://www.worldbank.org/en/publication/globalfindex", "Comércio e empresas", "CSV", CC_BY, no_site="sim", notas="Via Banco Mundial."),
    f("bodiva", "BODIVA — Bolsa de Dívida e Valores de Angola", "https://www.bodiva.ao", "Comércio e empresas", "PDF / portal", no_site="documentos"),
    f("bna_banca", "BNA — Sistema bancário", "https://www.bna.ao", "Comércio e empresas", "PDF", no_site="documentos"),
    f("arseg", "ARSEG — Seguros e fundos de pensões", "https://www.arseg.ao", "Comércio e empresas", "PDF", no_site="documentos"),
    f("bancos", "Relatórios anuais dos bancos", "https://www.bna.ao", "Comércio e empresas", "PDF", no_site="documentos"),
    # Território, clima, agricultura
    f("dpa", "Nova Divisão Político-Administrativa (21 províncias)", "https://diariodarepublica.gov.ao", "Território", "Diário da República"),
    f("hdx", "OCHA / HDX — limites administrativos", "https://data.humdata.org/dataset/cod-ab-ago", "Território", "SHP / GeoJSON", "CC BY-IGO.", no_site="sim", notas="Base do mapa de 18 províncias."),
    f("geoboundaries", "geoBoundaries / GADM", "https://www.geoboundaries.org", "Território", "GeoJSON", CC_BY, no_site="documentos"),
    f("worldpop", "WorldPop", "https://hub.worldpop.org/geodata/listing?id=29", "Território", "GeoTIFF", CC_BY, no_site="documentos"),
    f("osm", "OpenStreetMap", "https://www.openstreetmap.org", "Território", "API", "ODbL.", no_site="documentos"),
    f("gfw", "Global Forest Watch", "https://www.globalforestwatch.org/dashboards/country/AGO/", "Território", "API", CC_BY, no_site="sim", notas="Via Our World in Data."),
    f("firms", "NASA FIRMS — queimadas", "https://firms.modaps.eosdis.nasa.gov", "Território", "API", "Domínio público (EUA).", no_site="documentos"),
    f("cckp", "Banco Mundial — Climate Change Knowledge Portal / CHIRPS", "https://climateknowledgeportal.worldbank.org/country/angola", "Território", "CSV / GeoTIFF", CC_BY, no_site="documentos"),
    f("emdat", "EM-DAT — desastres naturais", "https://www.emdat.be", "Território", "CSV com registo", "Uso não comercial com citação.", no_site="sim", notas="Via Our World in Data."),
    f("fewsnet", "FEWS NET / IPC — insegurança alimentar", "https://fews.net/southern-africa/angola", "Território", "Portal", "Reutilização com citação.", no_site="documentos"),
    f("fao", "FAO — FAOSTAT", "https://www.fao.org/faostat/en/#country/7", "Território", "API", CC_BY, no_site="sim", notas="Via Our World in Data e Banco Mundial."),
    f("wfp", "PAM / FAO GIEWS — preços de alimentos", "https://dataviz.vam.wfp.org", "Território", "CSV", "Reutilização com citação.", no_site="documentos"),
    # Governação, eleições, justiça
    f("cne", "CNE — Comissão Nacional Eleitoral", "https://www.cne.ao", "Governação", "PDF / portal"),
    f("dr", "Diário da República I Série (Imprensa Nacional)", "https://diariodarepublica.gov.ao", "Governação", "PDF", no_site="documentos"),
    f("parlamento", "Assembleia Nacional", "https://www.parlamento.ao", "Governação", "Portal", no_site="documentos"),
    f("pgr", "PGR — recuperação de activos", "https://www.pgr.ao", "Governação", "Comunicados", no_site="documentos"),
    f("ti", "Transparency International — CPI", "https://www.transparency.org/en/countries/angola", "Governação", "CSV", "CC BY-ND 4.0.", no_site="sim", notas="Via Our World in Data."),
    f("iiag", "Mo Ibrahim — Índice de Governação Africana", "https://iiag.online", "Governação", "CSV com registo", "Reutilização com citação.", no_site="documentos"),
    f("vdem", "V-Dem", "https://v-dem.net", "Governação", "CSV", CC_BY, no_site="sim", notas="Via Our World in Data."),
    f("freedom_house", "Freedom House", "https://freedomhouse.org/country/angola", "Governação", "Excel", "Reutilização com citação.", no_site="sim", notas="Via Our World in Data."),
    f("rsf", "RSF — Repórteres sem Fronteiras", "https://rsf.org/en/country/angola", "Governação", "CSV", "Reutilização com citação.", no_site="sim", notas="Via Our World in Data."),
    f("acled", "ACLED — protestos e conflitos", "https://acleddata.com", "Governação", "API com registo", "Licença restringe redistribuição: só ligação.", no_site="documentos"),
    # Infraestruturas e serviços
    f("inacom", "INACOM — telecomunicações", "https://www.inacom.gov.ao", "Infraestruturas", "PDF", no_site="documentos"),
    f("uit", "UIT / GSMA — telecomunicações", "https://datahub.itu.int", "Infraestruturas", "CSV", "Reutilização com citação.", no_site="sim", notas="Via Banco Mundial."),
    f("transportes", "Portos, caminhos-de-ferro (CFL, CFB, CFM)", "https://www.mintrans.gov.ao", "Infraestruturas", "PDF", no_site="documentos"),
    f("aviacao", "ANAC / TAAG — tráfego aéreo", "https://www.anac.gov.ao", "Infraestruturas", "PDF", no_site="documentos"),
    f("epal", "EPAL / MINEA — água", "https://www.epal.ao", "Infraestruturas", "PDF", no_site="documentos"),
    f("jmp", "OMS/UNICEF — JMP água e saneamento", "https://washdata.org", "Infraestruturas", "CSV", "Reutilização com citação.", no_site="sim", notas="Via Banco Mundial."),
    # Ajuda e financiamento externo
    f("oecd_crs", "OCDE — Creditor Reporting System", "https://data-explorer.oecd.org", "Ajuda externa", "API", "Reutilização com citação.", no_site="sim", notas="Via Banco Mundial e OWID."),
    f("iati", "IATI — projectos financiados", "https://d-portal.org/ctrack.html?country_code=AO", "Ajuda externa", "API", "Licenças abertas dos publicadores.", no_site="documentos"),
    f("wb_projetos", "Banco Mundial e BAD — projectos em Angola", "https://projects.worldbank.org/en/projects-operations/projects-list?countrycode_exact=AO", "Ajuda externa", "API", CC_BY, no_site="documentos"),
    f("aiddata", "AidData — financiamento chinês", "https://www.aiddata.org/data/aiddatas-global-chinese-development-finance-dataset-version-3-0", "Ajuda externa", "CSV", "Reutilização com citação.", no_site="documentos"),
    f("wb_remessas", "Banco Mundial — remessas", "https://www.worldbank.org/en/topic/migration", "Ajuda externa", "API", CC_BY, no_site="sim", notas="Via Banco Mundial."),
]

POR_ID = {x["id"]: x for x in FONTES}
