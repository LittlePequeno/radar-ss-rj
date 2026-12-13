#!/usr/bin/env python3
"""Monta data/curso.json: a fila de aulas do curso Serviço Social para Concursos (Hotmart),
na ordem do plano 2027, agrupadas em blocos diários.
- fila "ss": seg a qui. Bloco de até ~40 min de vídeo (≈27 min em 1,5x) + questões no resto da sessão.
- fila "pt": sexta. Português (questões comentadas, FGV primeiro).
- fila "sab": sábado. Mentorias longas, simulados e revisões (bloco de 2h).
Rodar: python3 tools/build_curso.py"""
import json, re

def m(s):
    if not s: return None
    p = [int(x) for x in s.split(":")]
    return round((p[0]*3600+p[1]*60+p[2])/60) if len(p)==3 else round((p[0]*60+p[1])/60)

# (módulo nº, nome do módulo, [(aula, duração)])
SS = [
 (5,"Fundamentos Históricos e Teórico-Metodológicos",[("Introdução aos Fundamentos do Serviço Social",None),("Serviço Social: gênese da profissão e o capitalismo monopolista","27:37"),("Serviço Social: protoformas e a Igreja Católica","28:15"),("Serviço Social: institucionalização e o positivismo","24:48"),("Serviço Social de caso, grupo e comunidade","43:56"),("Sincretismo: a tese de José Paulo Netto",None),("Movimento de Reconceituação","28:35"),("Serviço Social e Contemporaneidade","50:49"),("Questões Comentadas de Fundamentos",None)]),
 (6,"Questão Social e Serviço Social",[("Conceito de \"questão social\" e o pauperismo","31:29"),("Elementos históricos da \"questão social\"","38:59"),("O objeto de trabalho do Serviço Social","45:37"),("Questão Social e desafios contemporâneos no neoliberalismo","30:53"),("Novas expressões, a pobreza e a exclusão social","31:08")]),
 (8,"Ética Profissional e Projeto Ético-Político",[("Fundamentos da Ética, a Moral e o Cotidiano","43:55"),("Ética Profissional","46:54"),("Projeto Ético-político","47:27")]),
 (9,"Código de Ética Profissional",[("Introdução","28:55"),("Princípios Profissionais","24:28"),("Conjunto CFESS/CRESS","09:24"),("Direitos e Responsabilidades Gerais","37:28"),("Relações Profissionais: direitos, deveres e vedações","12:42"),("Sigilo e relação profissional com a justiça","16:01"),("Infrações disciplinares e penalidades","24:42")]),
 (10,"Lei de Regulamentação (Lei 8.662/93)",[("Introdução e requisitos para o exercício","15:55"),("Competências e atribuições profissionais","15:46"),("Atribuições privativas e 30h semanais","28:19"),("Entidades da categoria: CFESS/CRESS","28:43"),("Penalidades, anuidade e outras disposições","23:58")]),
 (11,"Resoluções do CFESS",[("Resolução 533/2008 (Supervisão Direta de Estágio)","36:38"),("Resolução 557/2009 (Documentos em equipe multi)","31:26"),("Resolução 568/2010 (Multas)","19:33"),("Resolução 569/2010 (Vedação de terapias)","25:40"),("Resolução 572/2010 (Registro/cargos genéricos)","22:30")]),
 (13,"Instrumentalidade",[("Instrumentalidade: introdução","26:48"),("Compreendendo a Instrumentalidade","21:21"),("Condições objetivas e subjetivas e categorias importantes","17:37"),("Racionalidade e utilidade social da profissão","34:57"),("Dimensões da profissão","21:55")]),
 (14,"Instrumentos Profissionais",[("Instrumentos Profissionais","37:39"),("Estudo Social","45:01"),("Estudo Socioeconômico","32:46"),("Entrevista","47:11"),("Entrevista institucional e domiciliar","34:09"),("Orientação, encaminhamento e articulação da rede","24:08"),("Documentos: Registros","28:26"),("Declaração de Atendimento","17:52"),("Encaminhamento","16:35"),("Formulário e Prontuários","11:25"),("Informe em Serviço Social","10:39"),("Diário de campo","14:50"),("Relatório Social","19:33"),("Laudo Social","27:44"),("Parecer Social","35:56"),("Perícia Social em Serviço Social","20:45")]),
 (22,"LOAS (Lei 8.742/93)",[("LOAS: objetivos e entidades da Assistência Social","33:30"),("LOAS: princípios e diretrizes","23:53"),("LOAS: Organização e Gestão: SUAS, proteções sociais e CadÚnico","27:11"),("LOAS: competências da União, estados, municípios e DF","34:02"),("LOAS: conselhos de Assistência Social","27:00"),("LOAS: BPC","28:14"),("LOAS: benefícios eventuais","21:45"),("LOAS: serviços, programas e projetos","27:03"),("LOAS: auxílio-inclusão","30:26"),("LOAS: financiamento","23:28"),("LOAS: disposições gerais","15:51")]),
 (23,"Política de Assistência Social e SUAS",[("Política Nacional de Assistência Social (PNAS)","36:41"),("Tipificação Nacional dos Serviços Socioassistenciais","40:23"),("Programa Bolsa Família e Condicionalidades","33:55"),("Parâmetros de Atuação na Assistência Social","36:02")]),
 (24,"NOB/SUAS 2012",[("NOB/SUAS 2012: Partes 1 a 3","34:18"),("NOB/SUAS 2012: Partes 4 a 6","36:14"),("NOB/SUAS 2012: Questões Comentadas","32:44")]),
 (32,"Famílias e Serviço Social",[("História da Família","42:04"),("Conceitos e tipos de famílias","18:55"),("Proteção social: propostas familista e protetiva","30:51"),("Serviço Social e trabalho com famílias","44:53")]),
 (15,"Política Social e Serviço Social",[("Concepção e Conceito","26:35"),("Fundamentos Históricos e Econômicos","45:04"),("Welfare State e o Estado de Bem-Estar Social","30:40"),("Formação Histórica no Brasil","35:13"),("Crise, Neoliberalismo e Contrarreformas","26:10"),("A Relação com o Serviço Social e o Projeto Ético-Político","18:09")]),
 (16,"Políticas Públicas",[("Conceitos e Tipologias","18:56"),("Ciclos de Políticas Públicas","27:04"),("Federalismo, Descentralização e Sistemas","28:58"),("Intersetorialidade e Trabalho em Rede","37:21")]),
 (21,"Planejamento em Serviço Social",[("Planejamento em Serviço Social","44:08"),("Avaliação de projetos sociais","41:25"),("Projetos Sociais","23:32")]),
 (33,"ECA",[("Disposições Preliminares do ECA","34:48"),("Direitos Fundamentais das Crianças e Adolescentes","27:42"),("Família e Direito à Convivência Familiar e Comunitária","34:41"),("Família Natural e Extensa","35:27"),("Família substituta: Guarda e Tutela","23:44"),("Família substituta: adoção","41:05"),("Educação, Cultura, Esporte, Lazer e Profissionalização","32:34"),("Prevenção, produtos e serviços e autorização para viajar","20:05"),("Política de Atendimento e das Entidades","28:05"),("Das Medidas de Proteção","44:16"),("Ato Infracional e Medidas Socioeducativas","25:27"),("Medidas Pertinentes aos Pais ou Responsável","11:01"),("Conselho Tutelar","41:50")]),
 (38,"Estatuto da Pessoa Idosa",[("Disposições Preliminares e Direitos Fundamentais","41:47"),("Direito à Vida, Liberdade e Respeito, Saúde e Alimentos","28:05"),("Direito à Educação, Lazer, Trabalho e Previdência","30:03"),("Direito à Assistência Social, Habitação e Transporte","27:55"),("Medidas de Proteção e Política de Atendimento","38:21"),("Do Acesso à Justiça","12:48"),("Questões Comentadas","09:42")]),
 (40,"Estatuto da Pessoa com Deficiência",[("Proteção às Pessoas com Deficiência","23:40"),("Disposições Gerais","39:05"),("Definições","25:38"),("Igualdade e Não Discriminação","30:20"),("Direito à Habilitação e Reabilitação","12:17"),("Direito à Saúde","17:47"),("Direito à Assistência Social e Previdência Social","09:42"),("Acessibilidade e Disposições Gerais","09:41")]),
 (39,"Lei Maria da Penha",[("Disposições Preliminares","25:30"),("Da Violência Doméstica e Familiar Contra a Mulher","15:21"),("Das Formas de Violência","23:04"),("Prevenção e Assistência à Mulher em Situação de Violência","29:00"),("Das Medidas Protetivas de Urgência","19:31"),("Equipe de Atendimento Multidisciplinar e Disposições Finais","29:35")]),
 (27,"Política de Saúde",[("História da Saúde no Brasil","29:58"),("Modelos e determinantes sociais","39:04"),("SUS na Constituição Federal","41:04")]),
 (28,"SUS: Lei 8.080/90",[("8.080: disposição preliminar e disposições gerais","31:49"),("8.080: objetivos e atribuições","45:10"),("8.080: princípios e diretrizes","22:32"),("8.080: organização, direção e gestão","31:24"),("8.080: competência e atribuições","58:12"),("8.080: financiamento, planejamento e orçamento","33:20")]),
 (29,"Legislações do SUS",[("Lei 8.142/1990: controle social e financiamento","28:04"),("Política Nacional de Humanização (PNH)","31:04"),("PNAB: Política Nacional de Atenção Básica","63:53"),("Redes de Atenção à Saúde (RAS)","42:01")]),
 (26,"Serviço Social e Saúde",[("Parâmetros de Atuação do Assistente Social na Saúde","2:49:53")]),
 (31,"Saúde Mental",[("Reforma Psiquiátrica","36:37"),("Lei 10.216/2001: Política Nacional de Saúde Mental","41:12")]),
 (37,"SINASE",[("Disposições Gerais","33:00"),("Das competências","26:52"),("Planos e Programas de Atendimento Socioeducativo","31:58"),("Execução das Medidas","32:08")]),
 (17,"Crise do Capital",[("Crise","47:09"),("Reestruturação Produtiva","47:07"),("Contrarreforma do Estado e Neoliberalismo","31:10"),("Neoliberalismo e Pós-modernidade","30:31")]),
 (19,"Interdisciplinaridade",[("Inter/Multi/Pluri/Transdisciplinaridade","1:00:28"),("Interdisciplinaridade e Serviço Social","40:33")]),
 (18,"Assessoria e Consultoria",[("Introdução à assessoria e consultoria","44:03"),("Conceitos de assessoria e consultoria","25:21")]),
 (20,"Dimensão Investigativa e Pesquisa",[("Pesquisa","30:23"),("Pesquisa e Serviço Social","32:34"),("Tipos de Pesquisa","32:30")]),
 (7,"Formação Profissional (ABEPSS)",[("Diretrizes Curriculares da ABEPSS","37:27"),("Estruturas e Conteúdos das Diretrizes","38:41")]),
]
PT = [(61,"Questões Comentadas de Português",[("Questões comentadas FGV: Bloco 01","2:11:49"),("Questões comentadas FGV: Bloco 02",None),("Clube As FGV: Bloco 01","1:55:47"),("Clube As FGV: Bloco 02","1:37:20"),("Mentoria ao vivo de Língua Portuguesa (Prof. Jobson)","1:41:37"),("Questões comentadas FCC: Bloco 01","41:44"),("Questões comentadas FCC: Bloco 02","28:43"),("Questões comentadas IBFC","1:38:17"),("Questões comentadas IDECAN: Bloco 01","57:15"),("Questões comentadas IDECAN: Bloco 02","31:14")])]
SAB = [
 (5,"Fundamentos",[("Simulado: Fundamentos do Serviço Social",None),("Mentoria Além do Gabarito: Fundamentos","2:07:46")]),
 (8,"Ética",[("Mentoria Direto na Questão: Ética, Legislação Profissional e Resoluções","1:53:28")]),
 (11,"Resoluções",[("Simulado: Resoluções do CFESS",None)]),
 (23,"Assistência Social",[("Revisão de Assistência Social para Concursos: SEDES-DF","1:20:37"),("Assistência Social como Direito","2:32:25")]),
 (50,"Questões de Serviço Social",[("Mentoria Direto na Questão: Assistência Social","2:14:26")]),
 (16,"Política Social",[("Master Mentoria: Política Social","1:56:36")]),
 (21,"Planejamento",[("Mentoria ao Vivo: Planejamento","1:35:48")]),
 (33,"ECA",[("Direto na Questão: ECA","2:07:07")]),
 (38,"Pessoa Idosa",[("Mentoria: Política Nacional do Idoso","2:22:04")]),
 (66,"FGV",[("Clube As FGV: Questões de Serviço Social 1","2:09:46"),("Clube As FGV: Questões de Serviço Social 2","2:05:46")]),
 (29,"Saúde",[("Mentoria Direto na Questão: Intensivão da Saúde","2:34:09")]),
 (67,"FGV",[("Clube As FGV: Questões de Serviço Social 3","1:45:25"),("Clube As FGV: Questões de Serviço Social 4","1:55:56"),("Revisão FGV 1: Questões de Serviço Social","2:30:14"),("Revisão FGV 2: Questões de Serviço Social","2:50:26"),("Mentoria Esquenta FCC e FGV: Direto na Questão","3:08:56")]),
 (50,"Revisão",[("Mentoria Mega Revisão Direto na Questão de Serviço Social","2:39:17"),("Mentoria Mega Revisão para Concursos","3:01:14")]),
]

def blocos(fila, mods, limite):
    out, cur, tot = [], [], 0
    def fecha():
        nonlocal cur, tot
        if cur: out.append({"id": f"{fila}-{len(out)+1:03d}", "fila": fila, "min": tot, "aulas": cur}); cur, tot = [], 0
    for n, nome, aulas in mods:
        for t, d in aulas:
            mi = m(d) or (25 if "uest" in t else 20)
            if fila == "ss":
                if cur and (tot + mi > limite or cur[-1]["mod"] != n): fecha()
            else:
                fecha()
            cur.append({"mod": n, "modulo": nome, "aula": t, "min": mi}); tot += mi
    fecha()
    return out

curso = {"velocidade": 1.5, "nota": "Ordem do plano 2027. Seg a qui: fila ss. Sexta: fila pt. Sábado: fila sab.",
         "blocos": blocos("ss", SS, 40) + blocos("pt", PT, 0) + blocos("sab", SAB, 0)}
json.dump(curso, open("data/curso.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
c = Counter(b["fila"] for b in curso["blocos"]); print(c)
