# Radar SS·RJ

Site estático (GitHub Pages) que lista concursos de Assistente Social no Rio de Janeiro e região metropolitana.
Dono: Pequeno (raphapequeno@gmail.com). Respostas e textos em português, sem travessão (—).

## Arquivos
- `estudos.html`: página de estudos (alvos, checklist da semana, placar de questões, cronograma 2027). Checklist e placar ficam no localStorage do aparelho.
- `data/curso.json` (gerado por `tools/build_curso.py`): fila de aulas do curso "Serviço Social para Concursos" (Hotmart) na ordem do plano, em blocos. Filas: `ss` (seg a qui, até ~40 min de vídeo), `pt` (sexta, português), `sab` (sábado, mentorias e simulados). Modo fila: aula não vista espera. Plano começa em 04/01/2027 (antes disso o app mostra folga). Progresso em localStorage (`radar-curso`). `curso.js` é o helper compartilhado.
- `data/questoes.json`: questões de Serviço Social de provas FGV 2026 (SES-TO, SEDUC-PA, MPE-ES, NAV Brasil, TJRJ, TJSC, ALERJ, ALERO), com módulo do curso (`mod`) e gabarito. `tools/attach_questoes.py` distribui pelos blocos (`questoes` em curso.json); rodar depois de `build_curso.py`. `questoes.html?b=<bloco>` é o quiz (registra no Placar e guarda erros em `radar-erros`).
- `foco.html`: timer Pomodoro 45/15 com a matéria do dia. Ao fechar a meta do dia (1 sessão seg a sex, 2 no sábado), marca o checklist sozinho. Sessões extras são opcionais. Histórico em localStorage (`radar-foco`).
- `gen_ics.py` → `agenda.ics`: calendário assinável (webcal) com plano ideal da fila do curso (cada dia com a aula prevista; seg a sex 7h30 a 8h30, sábado dia inteiro), prazos (inscrição e prova) e alerta de edital dos alvos. Rodar `python3 gen_ics.py` sempre que mudar o JSON e commitar o `agenda.ics` junto.
- `manifest.webmanifest` + `icons/`: app na tela inicial do iPhone (Safari > Compartilhar > Adicionar à Tela de Início).
- `index.html`: site inteiro (HTML/CSS/JS, sem build). Lê `data/concursos.json`.
- `data/concursos.json`: banco de dados. Nunca apagar eventos antigos: o seletor de data do site depende do histórico.
- `templates/email-exemplo.html`: modelo do e-mail semanal (Gmail-safe: só tabelas, `bgcolor` + `style`, `<font color>`).

## Escopo da pesquisa
- Região: capital + região metropolitana (Niterói, São Gonçalo, Duque de Caxias, Nova Iguaçu, Belford Roxo, São João de Meriti, Maricá, Itaboraí, Magé, Mesquita, Nilópolis, Queimados, Japeri, Itaguaí, Seropédica, Paracambi, Guapimirim, Tanguá, Rio Bonito, Cachoeiras de Macacu, Petrópolis).
- Tipos: edital publicado (efetivo), concurso autorizado/banca definida, estatais e federais (Petrobras, Transpetro, UFRJ, UFF, UNIRIO, Fiocruz, INSS, EBSERH, CEFET, Marinha etc.).
- Fora do escopo: processo seletivo temporário/PSS só com análise de currículo.

## Trilhas
- `trilha: "ss"` (padrão): concursos de Assistente Social. É o objetivo principal.
- `trilha: "planob"`: nível médio ou qualquer graduação, lotação no Rio. Cada um tem `filtro: {veredito, nota}`, com veredito `sim` (faz), `talvez`, `nao` (não faz) ou `avaliar` (sem edital pra julgar).
- Filtro do Plano B: (1) lotação no Rio; (2) pelo menos metade da prova é português, informática, raciocínio ou administração; (3) sem direito pesado (tributário, aduaneiro, civil). Reavaliar o veredito quando sair o edital (conteúdo programático).
- Plano B monitorado: Banco Central técnico, INSS técnico, Receita analista, UNIRIO Assistente em Administração. Avaliar também BB, CVM e ANS se surgir edital.
- No e-mail: seção "Plano B" curta, só com o que mudou e o veredito do filtro.

## O que aparece no Radar
- O Radar é um índice de concursos FUTUROS: só aparece o que está previsto, no forno (autorizado) ou com inscrições abertas.
- Concursos com inscrições encerradas, prova feita ou encerrados saem das abas Pra mim, Serviço Social e Plano B. Os dados continuam no JSON (histórico e seletor de data).
- Aba "Feitos": concursos com `quero: true` ou `feito: true` que já passaram (inscrições fechadas). Marcar `feito: true` quando o Pequeno disser que fez ou se inscreveu.
- No e-mail, não listar concursos que já passaram, exceto novidades de resultado dos "Feitos".

## Alvos "Eu quero"
- Concursos com `"quero": true` são prioridade do Pequeno (pode ser cargo de nível médio, como Assistente em Administração).
- Toda semana, pesquisar novidades específicas de cada alvo (edital, banca, cronograma, vagas).
- No e-mail: seção "★ Seus alvos" sempre no topo, com o status de cada alvo e o que mudou (ou "sem novidade").
- O usuário pode pedir pra marcar ou desmarcar alvos: basta mudar o campo `quero`.
- O botão "☆ Quero" do site abre uma issue no GitHub com título `quero: <id>` ou `nao-quero: <id>`. Toda semana, ler as issues abertas pela API pública do GitHub (repo público, sem token, endpoint /repos/LittlePequeno/radar-ss-rj/issues?state=open), aplicar na ordem do número e guardar os números em `issues_processados` no JSON pra não aplicar de novo.
- Sugestões: quando achar algo que encaixe bem no plano e não esteja marcado, pôr `"recomendado": "<motivo em 1 frase>"` no concurso. O site mostra "Sugestão do Radar" e o e-mail cita na seção de alvos. Ele marca se quiser.

## Atualização semanal (segunda, 8h)
1. Pesquisar notícias dos últimos 7 a 10 dias (WebSearch, modo extended): "concurso assistente social" + cada município/órgão; pciconcursos, folha dirigida/qconcursos, estratégia, gran, ssparaconcursos.
2. Para cada novidade confirmada: adicionar um evento `{data, status, texto, fonte}` ao concurso (ou criar o concurso). `data` = data do fato (publicação), não a da pesquisa.
   - status: `autorizado` (no forno), `aberto` (inscrições abertas), `andamento` (inscrições fechadas, prova/resultados), `encerrado` (homologado/finalizado), `previsto`.
   - Preencher vagas_ac, salario, inscricoes_ate, prova quando o edital trouxer.
   - `similaridade` com a Transpetro (Cesgranrio, ênfase Serviço Social: fundamentos, ética, Lei 8.662, instrumentalidade, planejamento/avaliação, Serviço Social na empresa, políticas sociais): `muito`, `parecido`, `pouco`.
3. Atualizar `atualizado_em`. Validar o JSON. Rodar `python3 gen_ics.py`. Commit "dados: semana de DD/MM" e push na `main`.
4. Mandar e-mail para raphapequeno@gmail.com no modelo de `templates/email-exemplo.html`: assunto "Radar SS·RJ #N · X editais abertos, Y no forno". Mostrar só o que mudou na semana + o que segue aberto, com link do site. Semana sem novidade: e-mail curto avisando isso.
5. Nunca inventar dado. Se não confirmar em fonte, não entra.
