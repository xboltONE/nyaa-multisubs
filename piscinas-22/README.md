# Materiais das 22 Piscinas — save partilhado

Este é o ficheiro de save (memory card) do espaço "Materiais das 22 Piscinas".
Qualquer pessoa com o espaço criado no seu Muse carrega o estado atual a partir daqui.

## Ficheiro de save
- `save.txt` — código de atualização atual, com data/hora dentro do código.
  Link direto: https://raw.githubusercontent.com/xboltONE/nyaa-multisubs/main/piscinas-22/save.txt

## Como usar no espaço
1. Abrir o espaço "Materiais das 22 Piscinas".
2. Botão de sincronizar/carregar código: o espaço vai buscar o `save.txt` ao link acima.
3. O espaço compara a data do save com a data dos dados locais: se o save for mais recente, substitui; se for mais antigo, avisa e só substitui com confirmação.

## Como atualizar o save
Quem atualizar os dados no seu espaço gera um novo código e substitui o conteúdo de `save.txt` neste repositório (o Diego faz isso através do Amigo). A data dentro do código é o que decide qual versão é a mais recente.

## Estrutura dos dados
22 piscinas, nomes editáveis (ex.: Casa 10A, Casa 10B). Cada piscina tem duas secções:
- Casa de máquinas (8): Filtro, Bomba, Máquina de eletrólise, Máquina de enchimento automático, Quadro elétrico, Coletor, Bypass do aquecimento, Bomba de aquecimento.
- Parte exterior (6): Ligação do retorno, Ligação do skimmer, Ligação do ralo de fundo, Ligação do vácuo, Fio elétrico do skimmer, Fio elétrico das luzes.
Estados por item: Falta, No local, Instalado.

## Prompt para criar o espaço igual noutro Muse
Pede ao teu Muse para criar o espaço "Materiais das 22 Piscinas" com a estrutura acima e com sincronização por código: gerar código copiável com data/hora, carregar código comparando a data (recusar mais antigo sem confirmação), e um botão para ir buscar o save a https://raw.githubusercontent.com/xboltONE/nyaa-multisubs/main/piscinas-22/save.txt

## Linguagem do Diego (atalhos)
- "Estão todos os equipamentos na casa de máquinas" = bomba de circulação, máquina de eletrólise, máquina de enchimento automático, quadro elétrico, coletor, bypass da bomba de aquecimento e bomba de aquecimento. O filtro é item à parte, confirmar separadamente.
- "As colagens exteriores estão todas" = ralo de fundo, vácuo, skimmer e retorno colados.
- As colagens podem estar feitas dos dois lados (casa de máquinas e piscina) ou só de um lado: "colagens da piscina estão todas", "colagens da casa de máquinas estão todas" ou "estão todas as colagens" (os dois lados). Interpretar conforme o que ele disser e registar nas notas da piscina qual o lado feito.
