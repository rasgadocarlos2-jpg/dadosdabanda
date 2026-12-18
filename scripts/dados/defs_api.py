"""Séries vindas de APIs públicas. Cada entrada: (id, código, nome, unidade, tema).

Os códigos são validados por `construir.py`: séries sem dados para Angola são
descartadas e aparecem no relatório final.
"""

# Banco Mundial — WDI e bases associadas (api.worldbank.org/v2, fonte 2 salvo indicação)
WB = [
    # Economia
    ("wb_pib_crescimento", "NY.GDP.MKTP.KD.ZG", "Crescimento anual do PIB real", "%", "economia"),
    ("wb_pib_usd", "NY.GDP.MKTP.CD", "PIB a preços correntes", "USD", "economia"),
    ("wb_pib_kz", "NY.GDP.MKTP.CN", "PIB a preços correntes, em kwanzas", "mil milhões Kz", "economia"),
    ("wb_pib_pc_usd", "NY.GDP.PCAP.CD", "PIB per capita", "USD", "economia"),
    ("wb_pib_pc_ppc", "NY.GDP.PCAP.PP.KD", "PIB per capita em paridade de poder de compra (constante 2021)", "USD internacionais", "economia"),
    ("wb_rnb_pc", "NY.GNP.PCAP.CD", "Rendimento nacional bruto per capita (método Atlas)", "USD", "economia"),
    ("wb_inflacao", "FP.CPI.TOTL.ZG", "Inflação, preços no consumidor (anual)", "%", "economia"),
    ("wb_deflator", "NY.GDP.DEFL.KD.ZG", "Inflação medida pelo deflator do PIB", "%", "economia"),
    ("wb_cambio", "PA.NUS.FCRF", "Taxa de câmbio oficial (média anual)", "Kz por USD", "economia"),
    ("wb_agricultura_pib", "NV.AGR.TOTL.ZS", "Agricultura, florestas e pescas no PIB", "% do PIB", "economia"),
    ("wb_industria_pib", "NV.IND.TOTL.ZS", "Indústria (inclui construção) no PIB", "% do PIB", "economia"),
    ("wb_transformadora_pib", "NV.IND.MANF.ZS", "Indústria transformadora no PIB", "% do PIB", "economia"),
    ("wb_servicos_pib", "NV.SRV.TOTL.ZS", "Serviços no PIB", "% do PIB", "economia"),
    ("wb_rendas_petroleo", "NY.GDP.PETR.RT.ZS", "Rendas do petróleo", "% do PIB", "petroleo"),
    ("wb_rendas_recursos", "NY.GDP.TOTL.RT.ZS", "Rendas totais dos recursos naturais", "% do PIB", "petroleo"),
    ("wb_poupanca", "NY.GDS.TOTL.ZS", "Poupança interna bruta", "% do PIB", "economia"),
    ("wb_investimento", "NE.GDI.TOTL.ZS", "Formação bruta de capital", "% do PIB", "economia"),
    ("wb_consumo_familias", "NE.CON.PRVT.ZS", "Consumo das famílias", "% do PIB", "economia"),
    ("wb_consumo_governo", "NE.CON.GOVT.ZS", "Consumo do Estado", "% do PIB", "economia"),
    # Comércio externo e financiamento
    ("wb_comercio", "NE.TRD.GNFS.ZS", "Comércio (exportações + importações)", "% do PIB", "comercio"),
    ("wb_exportacoes", "NE.EXP.GNFS.CD", "Exportações de bens e serviços", "USD", "comercio"),
    ("wb_importacoes", "NE.IMP.GNFS.CD", "Importações de bens e serviços", "USD", "comercio"),
    ("wb_exp_combustiveis", "TX.VAL.FUEL.ZS.UN", "Combustíveis nas exportações de mercadorias", "% das exportações", "comercio"),
    ("wb_imp_alimentos", "TM.VAL.FOOD.ZS.UN", "Alimentos nas importações de mercadorias", "% das importações", "comercio"),
    ("wb_balanca_corrente", "BN.CAB.XOKA.GD.ZS", "Saldo da balança corrente", "% do PIB", "comercio"),
    ("wb_reservas", "FI.RES.TOTL.CD", "Reservas internacionais totais (inclui ouro)", "USD", "moeda"),
    ("wb_reservas_meses", "FI.RES.TOTL.MO", "Reservas em meses de importações", "meses", "moeda"),
    ("wb_ide", "BX.KLT.DINV.CD.WD", "Investimento directo estrangeiro, entradas líquidas", "USD", "comercio"),
    ("wb_remessas", "BX.TRF.PWKR.CD.DT", "Remessas pessoais recebidas", "USD", "comercio"),
    ("wb_ajuda_recebida", "DT.ODA.ODAT.CD", "Ajuda pública ao desenvolvimento recebida (líquida)", "USD", "ajuda"),
    # Moeda e banca
    ("wb_m2_pib", "FM.LBL.BMNY.GD.ZS", "Massa monetária (M2)", "% do PIB", "moeda"),
    ("wb_credito_privado", "FS.AST.PRVT.GD.ZS", "Crédito interno ao sector privado", "% do PIB", "moeda"),
    ("wb_taxa_juro_emprestimos", "FR.INR.LEND", "Taxa de juro dos empréstimos", "%", "moeda"),
    ("wb_taxa_juro_depositos", "FR.INR.DPST", "Taxa de juro dos depósitos", "%", "moeda"),
    ("wb_juro_real", "FR.INR.RINR", "Taxa de juro real", "%", "moeda"),
    ("wb_malparado", "FB.AST.NPER.ZS", "Crédito malparado", "% do crédito total", "moeda"),
    ("wb_balcoes", "FB.CBK.BRCH.P5", "Balcões de bancos comerciais", "por 100 000 adultos", "moeda"),
    ("wb_atm", "FB.ATM.TOTL.P5", "Caixas automáticos (ATM)", "por 100 000 adultos", "moeda"),
    # Finanças públicas
    ("wb_receita_estado", "GC.REV.XGRT.GD.ZS", "Receita do Estado (sem donativos)", "% do PIB", "financas"),
    ("wb_impostos", "GC.TAX.TOTL.GD.ZS", "Receita fiscal", "% do PIB", "financas"),
    ("wb_despesa_estado", "GC.XPN.TOTL.GD.ZS", "Despesa do Estado", "% do PIB", "financas"),
    ("wb_juros_despesa", "GC.XPN.INTP.ZS", "Juros da dívida", "% da despesa", "financas"),
    ("wb_despesa_militar", "MS.MIL.XPND.GD.ZS", "Despesa militar", "% do PIB", "financas"),
    ("wb_gasto_educacao", "SE.XPD.TOTL.GD.ZS", "Despesa pública em educação", "% do PIB", "educacao"),
    ("wb_gasto_saude_publico", "SH.XPD.GHED.GD.ZS", "Despesa pública em saúde", "% do PIB", "saude"),
    ("wb_gasto_saude_pc", "SH.XPD.CHEX.PC.CD", "Despesa total em saúde per capita", "USD", "saude"),
    ("wb_gasto_saude_bolso", "SH.XPD.OOPC.CH.ZS", "Despesa em saúde paga do bolso", "% da despesa em saúde", "saude"),
    # Dívida externa (International Debt Statistics)
    ("wb_divida_externa", "DT.DOD.DECT.CD", "Dívida externa total", "USD", "divida"),
    ("wb_divida_externa_rnb", "DT.DOD.DECT.GN.ZS", "Dívida externa total", "% do RNB", "divida"),
    ("wb_divida_ppg", "DT.DOD.DPPG.CD", "Dívida externa pública e com garantia pública", "USD", "divida"),
    ("wb_servico_divida_ext", "DT.TDS.DECT.EX.ZS", "Serviço da dívida externa", "% das exportações", "divida"),
    # População
    ("wb_populacao", "SP.POP.TOTL", "População total", "pessoas", "populacao"),
    ("wb_pop_crescimento", "SP.POP.GROW", "Crescimento da população", "%", "populacao"),
    ("wb_pop_0_14", "SP.POP.0014.TO.ZS", "População com 0 a 14 anos", "%", "populacao"),
    ("wb_pop_65", "SP.POP.65UP.TO.ZS", "População com 65 ou mais anos", "%", "populacao"),
    ("wb_pop_urbana", "SP.URB.TOTL.IN.ZS", "População urbana", "%", "populacao"),
    ("wb_pop_luanda", "EN.URB.LCTY.UR.ZS", "População da maior cidade (Luanda)", "% da população urbana", "populacao"),
    ("wb_natalidade", "SP.DYN.CBRT.IN", "Taxa bruta de natalidade", "por 1 000 pessoas", "populacao"),
    ("wb_fecundidade", "SP.DYN.TFRT.IN", "Índice sintético de fecundidade", "filhos por mulher", "populacao"),
    ("wb_fecundidade_adolescente", "SP.ADO.TFRT", "Fecundidade das adolescentes", "nascimentos por 1 000 mulheres 15-19", "populacao"),
    ("wb_esperanca_vida", "SP.DYN.LE00.IN", "Esperança de vida à nascença", "anos", "saude"),
    ("wb_esperanca_vida_m", "SP.DYN.LE00.FE.IN", "Esperança de vida à nascença, mulheres", "anos", "saude"),
    ("wb_esperanca_vida_h", "SP.DYN.LE00.MA.IN", "Esperança de vida à nascença, homens", "anos", "saude"),
    ("wb_migracao_liquida", "SM.POP.NETM", "Migração líquida", "pessoas", "populacao"),
    # Pobreza e desigualdade
    ("wb_pobreza_215", "SI.POV.DDAY", "Pobreza extrema (linha internacional)", "% da população", "pobreza"),
    ("wb_pobreza_nacional", "SI.POV.NAHC", "Pobreza pela linha nacional", "% da população", "pobreza"),
    ("wb_gini", "SI.POV.GINI", "Índice de Gini", "0-100", "pobreza"),
    ("wb_rendimento_10_mais_ricos", "SI.DST.10TH.10", "Rendimento dos 10% mais ricos", "% do total", "pobreza"),
    ("wb_rendimento_20_mais_pobres", "SI.DST.FRST.20", "Rendimento dos 20% mais pobres", "% do total", "pobreza"),
    # Saúde
    ("wb_mortalidade_infantil", "SP.DYN.IMRT.IN", "Mortalidade infantil (menos de 1 ano)", "por 1 000 nados-vivos", "saude"),
    ("wb_mortalidade_menores5", "SH.DYN.MORT", "Mortalidade de menores de 5 anos", "por 1 000 nados-vivos", "saude"),
    ("wb_mortalidade_neonatal", "SH.DYN.NMRT", "Mortalidade neonatal", "por 1 000 nados-vivos", "saude"),
    ("wb_mortalidade_materna", "SH.STA.MMRT", "Mortalidade materna", "por 100 000 nados-vivos", "saude"),
    ("wb_partos_assistidos", "SH.STA.BRTC.ZS", "Partos assistidos por pessoal qualificado", "%", "saude"),
    ("wb_vacina_sarampo", "SH.IMM.MEAS", "Vacinação contra o sarampo", "% de crianças 12-23 meses", "saude"),
    ("wb_vacina_dtp3", "SH.IMM.IDPT", "Vacinação DTP3", "% de crianças 12-23 meses", "saude"),
    ("wb_malaria", "SH.MLR.INCD.P3", "Incidência de malária", "por 1 000 pessoas em risco", "saude"),
    ("wb_tuberculose", "SH.TBS.INCD", "Incidência de tuberculose", "por 100 000 pessoas", "saude"),
    ("wb_hiv", "SH.DYN.AIDS.ZS", "Prevalência de VIH", "% da população 15-49", "saude"),
    ("wb_desnutricao_cronica", "SH.STA.STNT.ZS", "Desnutrição crónica (baixa estatura) em menores de 5", "%", "saude"),
    ("wb_desnutricao", "SN.ITK.DEFC.ZS", "Prevalência de subnutrição", "% da população", "saude"),
    ("wb_medicos", "SH.MED.PHYS.ZS", "Médicos", "por 1 000 pessoas", "saude"),
    ("wb_camas_hospital", "SH.MED.BEDS.ZS", "Camas de hospital", "por 1 000 pessoas", "saude"),
    # Educação
    ("wb_alfabetizacao", "SE.ADT.LITR.ZS", "Alfabetização de adultos", "%", "educacao"),
    ("wb_alfabetizacao_jovens", "SE.ADT.1524.LT.ZS", "Alfabetização de jovens 15-24", "%", "educacao"),
    ("wb_matricula_primaria", "SE.PRM.ENRR", "Taxa bruta de matrícula, primário", "%", "educacao"),
    ("wb_matricula_secundaria", "SE.SEC.ENRR", "Taxa bruta de matrícula, secundário", "%", "educacao"),
    ("wb_matricula_superior", "SE.TER.ENRR", "Taxa bruta de matrícula, superior", "%", "educacao"),
    ("wb_conclusao_primaria", "SE.PRM.CMPT.ZS", "Taxa de conclusão do primário", "%", "educacao"),
    ("wb_alunos_professor", "SE.PRM.ENRL.TC.ZS", "Alunos por professor, primário", "alunos", "educacao"),
    ("wb_criancas_fora_escola", "SE.PRM.UNER.ZS", "Crianças fora da escola, idade do primário", "%", "educacao"),
    # Trabalho
    ("wb_desemprego", "SL.UEM.TOTL.ZS", "Desemprego (estimativa modelada da OIT)", "% da força de trabalho", "trabalho"),
    ("wb_desemprego_jovem", "SL.UEM.1524.ZS", "Desemprego jovem 15-24 (estimativa OIT)", "%", "trabalho"),
    ("wb_participacao_laboral", "SL.TLF.CACT.ZS", "Taxa de participação na força de trabalho", "% da pop. 15+", "trabalho"),
    ("wb_participacao_mulheres", "SL.TLF.CACT.FE.ZS", "Participação das mulheres na força de trabalho", "% das mulheres 15+", "trabalho"),
    ("wb_emprego_vulneravel", "SL.EMP.VULN.ZS", "Emprego vulnerável", "% do emprego", "trabalho"),
    ("wb_emprego_agricultura", "SL.AGR.EMPL.ZS", "Emprego na agricultura", "% do emprego", "trabalho"),
    # Infraestruturas, energia, ambiente
    ("wb_eletricidade", "EG.ELC.ACCS.ZS", "Acesso à electricidade", "% da população", "energia"),
    ("wb_eletricidade_rural", "EG.ELC.ACCS.RU.ZS", "Acesso à electricidade, meio rural", "% da população rural", "energia"),
    ("wb_cozinha_limpa", "EG.CFT.ACCS.ZS", "Acesso a combustíveis limpos para cozinhar", "% da população", "energia"),
    ("wb_renovaveis", "EG.FEC.RNEW.ZS", "Energia renovável no consumo final", "%", "energia"),
    ("wb_eletricidade_hidro", "EG.ELC.HYRO.ZS", "Electricidade de origem hídrica", "% da produção", "energia"),
    ("wb_agua_basica", "SH.H2O.BASW.ZS", "Acesso a água potável básica", "% da população", "infraestruturas"),
    ("wb_saneamento_basico", "SH.STA.BASS.ZS", "Acesso a saneamento básico", "% da população", "infraestruturas"),
    ("wb_internet", "IT.NET.USER.ZS", "Pessoas que usam Internet", "% da população", "infraestruturas"),
    ("wb_telemovel", "IT.CEL.SETS.P2", "Subscrições de telemóvel", "por 100 pessoas", "infraestruturas"),
    ("wb_banda_larga", "IT.NET.BBND.P2", "Subscrições de banda larga fixa", "por 100 pessoas", "infraestruturas"),
    ("wb_floresta", "AG.LND.FRST.ZS", "Área florestal", "% do território", "ambiente"),
    ("wb_pesca_captura", "ER.FSH.CAPT.MT", "Pesca de captura", "toneladas", "agricultura"),
    ("wb_terra_agricola", "AG.LND.AGRI.ZS", "Terra agrícola", "% do território", "agricultura"),
    ("wb_producao_cereais", "AG.PRD.CREL.MT", "Produção de cereais", "toneladas", "agricultura"),
    ("wb_rendimento_cereais", "AG.YLD.CREL.KG", "Rendimento dos cereais", "kg por hectare", "agricultura"),
    ("wb_indice_alimentar", "AG.PRD.FOOD.XD", "Índice de produção alimentar", "2014-2016 = 100", "agricultura"),
    ("wb_pm25", "EN.ATM.PM25.MC.M3", "Poluição do ar, PM2,5 (média anual)", "µg/m³", "ambiente"),
    # Empresas e inclusão financeira
    ("wb_conta_bancaria", "FX.OWN.TOTL.ZS", "Adultos com conta numa instituição financeira ou móvel", "% dos 15+", "moeda"),
    ("wb_empresas_novas", "IC.BUS.NREG", "Novas empresas registadas", "número", "empresas"),
    # Género
    ("wb_mulheres_parlamento", "SG.GEN.PARL.ZS", "Mulheres no parlamento", "% dos lugares", "governacao"),
]

# Worldwide Governance Indicators (fonte 3 do Banco Mundial): estimativa de -2,5 a 2,5
WGI = [
    ("wgi_corrupcao", "GOV_WGI_CC.EST", "Controlo da corrupção (WGI)", "-2,5 a 2,5", "governacao"),
    ("wgi_eficacia", "GOV_WGI_GE.EST", "Eficácia do governo (WGI)", "-2,5 a 2,5", "governacao"),
    ("wgi_estabilidade", "GOV_WGI_PV.EST", "Estabilidade política e ausência de violência (WGI)", "-2,5 a 2,5", "governacao"),
    ("wgi_regulacao", "GOV_WGI_RQ.EST", "Qualidade da regulação (WGI)", "-2,5 a 2,5", "governacao"),
    ("wgi_estado_direito", "GOV_WGI_RL.EST", "Estado de direito (WGI)", "-2,5 a 2,5", "governacao"),
    ("wgi_voz", "GOV_WGI_VA.EST", "Voz e responsabilização (WGI)", "-2,5 a 2,5", "governacao"),
]

# FMI — DataMapper (WEO e outras bases)
IMF = [
    ("imf_pib_crescimento", "NGDP_RPCH", "Crescimento anual do PIB real (FMI, inclui projecções)", "%", "economia"),
    ("imf_pib_usd", "NGDPD", "PIB a preços correntes (FMI)", "mil milhões USD", "economia"),
    ("imf_pib_pc", "NGDPDPC", "PIB per capita (FMI)", "USD", "economia"),
    ("imf_inflacao", "PCPIPCH", "Inflação média anual (FMI, inclui projecções)", "%", "economia"),
    ("imf_inflacao_fim", "PCPIEPCH", "Inflação no fim do ano (FMI)", "%", "economia"),
    ("imf_divida", "GGXWDG_NGDP", "Dívida pública bruta (FMI)", "% do PIB", "divida"),
    ("imf_receita", "rev", "Receita do Estado (FMI)", "% do PIB", "financas"),
    ("imf_despesa", "exp", "Despesa do Estado (FMI)", "% do PIB", "financas"),
    ("imf_saldo", "GGXCNL_NGDP", "Saldo orçamental (FMI)", "% do PIB", "financas"),
    ("imf_balanca_corrente", "BCA_NGDPD", "Saldo da balança corrente (FMI)", "% do PIB", "comercio"),
    ("imf_populacao", "LP", "População (FMI)", "milhões", "populacao"),
]

# Our World in Data — gráficos (CSV). Cada um cita a fonte primária.
OWID = [
    ("owid_producao_petroleo", "oil-production-by-country", "Produção anual de petróleo (Energy Institute via OWID)", "TWh", "petroleo"),
    ("owid_producao_gas", "gas-production-by-country", "Produção anual de gás natural (Energy Institute via OWID)", "TWh", "petroleo"),
    ("owid_co2_per_capita", "co-emissions-per-capita", "Emissões de CO₂ per capita", "toneladas por pessoa", "ambiente"),
    ("owid_co2_total", "annual-co2-emissions-per-country", "Emissões anuais de CO₂", "toneladas", "ambiente"),
    ("owid_eletricidade_hidro", "share-electricity-hydro", "Electricidade de origem hídrica", "% da electricidade", "energia"),
    ("owid_eletricidade_fossil", "share-electricity-fossil-fuels", "Electricidade de origem fóssil", "% da electricidade", "energia"),
    ("owid_eletricidade_solar", "share-electricity-solar", "Electricidade de origem solar", "% da electricidade", "energia"),
    ("owid_esperanca_vida", "life-expectancy", "Esperança de vida à nascença (UN WPP via OWID)", "anos", "saude"),
    ("owid_mortalidade_infantil", "child-mortality-rate", "Mortalidade de menores de 5 anos (IGME via OWID)", "por 100 nados-vivos", "saude"),
    ("owid_mortalidade_materna", "maternal-mortality", "Mortalidade materna (via OWID)", "por 100 000 nados-vivos", "saude"),
    ("owid_vacina_dtp3", "share-of-children-immunized-dtp3", "Cobertura da vacina DTP3 (OMS/UNICEF via OWID)", "% de crianças de 1 ano", "saude"),
    ("owid_hiv_prevalencia", "share-of-population-infected-with-hiv-ihme", "Prevalência de VIH (IHME via OWID)", "% da população 15-49", "saude"),
    ("owid_fertilidade", "children-per-woman", "Taxa de fecundidade (UN WPP via OWID)", "filhos por mulher", "populacao"),
    ("owid_populacao_urbana", "share-of-population-urban", "Percentagem de população urbana", "%", "populacao"),
    ("owid_populacao_projecao", "population-with-un-projections", "População com projecções da ONU até 2100", "pessoas", "populacao"),
    ("owid_idade_mediana", "median-age", "Idade mediana (UN WPP via OWID)", "anos", "populacao"),
    ("owid_internet", "share-of-individuals-using-the-internet", "Pessoas que usam Internet (UIT via OWID)", "%", "infraestruturas"),
    ("owid_desnutricao", "prevalence-of-undernourishment", "Prevalência de subnutrição (FAO via OWID)", "% da população", "saude"),
    ("owid_eletricidade", "share-of-the-population-with-access-to-electricity", "Acesso à electricidade (via OWID)", "% da população", "energia"),
    ("owid_idh", "human-development-index", "Índice de Desenvolvimento Humano (PNUD via OWID)", "0-1", "pobreza"),
    ("owid_corrupcao_cpi", "ti-corruption-perception-index", "Índice de Percepção da Corrupção (Transparency International via OWID)", "0-100", "governacao"),
    ("owid_democracia_vdem", "electoral-democracy-index", "Índice de democracia eleitoral (V-Dem via OWID)", "0-1", "governacao"),
    ("owid_liberdade_fh", "political-rights-score-fh", "Direitos políticos (Freedom House via OWID)", "0-40", "governacao"),
    ("owid_liberdade_imprensa", "press-freedom-rsf", "Liberdade de imprensa (RSF via OWID)", "0-100", "governacao"),
    ("owid_florestas_perda", "tree-cover-loss", "Perda de coberto arbóreo (Global Forest Watch via OWID)", "hectares", "ambiente"),
    ("owid_desastres_mortes", "deaths-from-natural-disasters", "Mortes em desastres naturais (EM-DAT via OWID)", "pessoas", "ambiente"),
    ("owid_milho", "maize-production", "Produção de milho (FAO via OWID)", "toneladas", "agricultura"),
    ("owid_mandioca", "cassava-production", "Produção de mandioca (FAO via OWID)", "toneladas", "agricultura"),
    ("owid_ajuda_recebida", "foreign-aid-received-net", "Ajuda externa líquida recebida (OCDE via OWID)", "USD", "ajuda"),
]

# OMS — Global Health Observatory (OData)
WHO = [
    ("who_esperanca_vida_saudavel", "WHOSIS_000002", "Esperança de vida saudável (OMS)", "anos", "saude"),
    ("who_malaria_casos", "MALARIA_EST_CASES", "Casos estimados de malária (OMS)", "casos", "saude"),
    ("who_malaria_mortes", "MALARIA_EST_DEATHS", "Mortes estimadas por malária (OMS)", "mortes", "saude"),
    ("who_tb_incidencia", "MDG_0000000020", "Incidência de tuberculose (OMS)", "por 100 000 pessoas", "saude"),
    ("who_obesidade_adultos", "NCD_BMI_30A", "Obesidade em adultos (OMS)", "%", "saude"),
    ("who_hipertensao", "NCD_HYP_PREVALENCE_A", "Hipertensão em adultos 30-79 (OMS)", "%", "saude"),
    ("who_mortes_estrada", "RS_198", "Mortes na estrada (OMS)", "por 100 000 pessoas", "saude"),
    ("who_enfermeiros", "HWF_0006", "Enfermeiros e parteiras (OMS)", "por 10 000 pessoas", "saude"),
]

# OIT — ILOSTAT (rplumber). (id, indicador, filtros, nome, unidade, tema)
ILO = [
    ("ilo_desemprego_adultos", "UNE_2EAP_SEX_AGE_RT_A", {"sex": "SEX_T", "classif1": "AGE_YTHADULT_YGE15"},
     "Taxa de desemprego, 15+ (OIT)", "%", "trabalho"),
    ("ilo_desemprego_jovem", "UNE_2EAP_SEX_AGE_RT_A", {"sex": "SEX_T", "classif1": "AGE_YTHADULT_Y15-24"},
     "Taxa de desemprego jovem, 15-24 (OIT)", "%", "trabalho"),
    ("ilo_informalidade", "EMP_NIFL_SEX_RT_A", {"sex": "SEX_T"}, "Emprego informal (OIT)", "% do emprego", "trabalho"),
]

# Banco Mundial — International Debt Statistics (fonte 6)
IDS = [
    ("wb_divida_bilateral", "DT.DOD.BLAT.CD", "Dívida externa a credores bilaterais", "USD", "divida"),
    ("wb_divida_multilateral", "DT.DOD.MLAT.CD", "Dívida externa a credores multilaterais", "USD", "divida"),
    ("wb_divida_obrigacoes", "DT.DOD.PBND.CD", "Dívida externa em obrigações (eurobonds)", "USD", "divida"),
    ("wb_divida_bancos", "DT.DOD.PCBK.CD", "Dívida externa a bancos comerciais", "USD", "divida"),
]
