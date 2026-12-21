-- Espaço da Empresa — montagem (Amigo, na conta do Diego)
-- Vistas SÓ de leitura e só com colunas seguras para o espaço:
-- sem funcionarios.notas (tem IP/detalhes internos), sem
-- fila_mensagens.conteudo, sem segredos. O espaço nunca escreve.
-- Correr uma vez no Supabase (projeto empresa-diego) e depois
-- preencher SUPABASE_READ_KEY no index.html com a chave anon.
-- Nunca expor service_role no cliente.
-- Reversível: drop view espaco_*; (não apaga dados nenhuns)

create or replace view public.espaco_funcionarios as
select nome, tipo, estado,
       left(split_part(funcao, ':', 1), 70) as funcao_curta
from public.funcionarios;

create or replace view public.espaco_projetos as
select id, nome, estado, prioridade, dono
from public.projetos;

create or replace view public.espaco_tarefas as
select projeto_id, titulo, estado, dono, cadeado_por, prioridade
from public.tarefas;

create or replace view public.espaco_quotas as
select resource_id, used, total_allowed, reset_cycle, reset_at
from public.quotas;

create or replace view public.espaco_registos as
select funcionario, left(o_que_fez, 180) as o_que_fez, criado_em
from public.registos_turno;

create or replace view public.espaco_fila as
select de, para, urgente, criado_em, processado_em
from public.fila_mensagens;

grant select on public.espaco_funcionarios, public.espaco_projetos,
  public.espaco_tarefas, public.espaco_quotas, public.espaco_registos,
  public.espaco_fila to anon;
