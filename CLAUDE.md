# Radar SS·RJ

Site estático (GitHub Pages) que lista concursos de Assistente Social no Rio de Janeiro e região metropolitana.
Dono: Pequeno (raphapequeno@gmail.com). Respostas e textos em português, sem travessão (—).

## Arquivos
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

## Alvos "Eu quero"
- Concursos com `"quero": true` são prioridade do Pequeno (pode ser cargo de nível médio, como Assistente em Administração).
- Toda semana, pesquisar novidades específicas de cada alvo (edital, banca, cronograma, vagas).
- No e-mail: seção "★ Seus alvos" sempre no topo, com o status de cada alvo e o que mudou (ou "sem novidade").
- O usuário pode pedir pra marcar ou desmarcar alvos: basta mudar o campo `quero`.

## Atualização semanal (segunda, 8h)
1. Pesquisar notícias dos últimos 7 a 10 dias (WebSearch, modo extended): "concurso assistente social" + cada município/órgão; pciconcursos, folha dirigida/qconcursos, estratégia, gran, ssparaconcursos.
2. Para cada novidade confirmada: adicionar um evento `{data, status, texto, fonte}` ao concurso (ou criar o concurso). `data` = data do fato (publicação), não a da pesquisa.
   - status: `autorizado` (no forno), `aberto` (inscrições abertas), `andamento` (inscrições fechadas, prova/resultados), `encerrado` (homologado/finalizado), `previsto`.
   - Preencher vagas_ac, salario, inscricoes_ate, prova quando o edital trouxer.
   - `similaridade` com a Transpetro (Cesgranrio, ênfase Serviço Social: fundamentos, ética, Lei 8.662, instrumentalidade, planejamento/avaliação, Serviço Social na empresa, políticas sociais): `muito`, `parecido`, `pouco`.
3. Atualizar `atualizado_em`. Validar o JSON. Commit "dados: semana de DD/MM" e push na `main`.
4. Mandar e-mail para raphapequeno@gmail.com no modelo de `templates/email-exemplo.html`: assunto "Radar SS·RJ #N · X editais abertos, Y no forno". Mostrar só o que mudou na semana + o que segue aberto, com link do site. Semana sem novidade: e-mail curto avisando isso.
5. Nunca inventar dado. Se não confirmar em fonte, não entra.
