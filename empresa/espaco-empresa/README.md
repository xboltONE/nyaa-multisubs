# Espaço da Empresa — só visualização

Pedido do Diego (fila 32 + 37, 2026-12-21): clicar e entender de relance.
Visual primeiro, pouco texto, dark azul, telemóvel sem overflow.
Peça central: **organograma vivo** em código (caixas e linhas de quem
responde a quem), cada funcionário com o que faz e a **tarefa atual na
própria caixa**. Mais: quem está a trabalhar agora, cotas com barras,
projetos e estado, últimas ações.

Regra de arquitetura: espaços são só visualização; a informação vive no
Supabase (empresa-diego), os funcionários atualizam lá e o espaço lê de lá.
Atualiza sozinho a cada minuto e no botão ↻.

## Como lê

- Tarefa atual de cada funcionário = tarefa `em_curso` com
  `cadeado_por`/`dono` igual ao nome (alias `vm-amazon` →
  VM Amazon amigo-vm). Sem tarefa: "— livre"; estado `banco`: "💤 no banco".
- Caixa por ler aparece na caixa do destinatário (📬 n) e no topo "Agora",
  sem mostrar conteúdo das mensagens.
- Cotas: barra usado/total com % e data de renovação; reservas
  (`reset_cycle='never'`) dizem "reserva · não renova". Mais gastas primeiro.
- Hierarquia do organograma é desenho fixo (Diego → Amigo + Parceiro →
  Conselho / Processamento / Serviços); estado, função e tarefa vêm da base,
  por isso funcionário novo no tipo certo aparece sozinho.

## Montagem (Amigo, na conta do Diego)

1. Correr `montar.sql` no Supabase: cria vistas `espaco_*` só com colunas
   seguras (sem `funcionarios.notas`, que tem IP/detalhes internos, e sem
   `fila_mensagens.conteudo`) e dá SELECT ao papel `anon`. Reversível com
   `drop view`, não apaga dados.
2. Preencher `SUPABASE_READ_KEY` no `index.html` com a chave anon/de leitura.
   Nunca expor `service_role` no cliente.
3. Servir `index.html` como espaço. Sem chave, a página avisa e não lê nada.
4. Pré-visualização do desenho sem base: abrir `index.html?demo=1`
   (dados fictícios, assinalado no topo).

## Conselho

Voltas registadas em `conselho.md` (Groq velocidade, Gemini crítica da
estrutura, OpenRouter variedade) e na base (`tarefas`/`registos_turno`).
