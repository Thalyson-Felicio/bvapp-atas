'''
CT-25296-01 - Manter ata

Objetivo: Verificar que o usuário consegue cadastrar, consultar, atualizar e
excluir uma Ata, no mesmo fluxo. Só pode ser excluída a Ata que ainda não foi
oficializada (status "Rascunho").

Requisitos:
- RF-25296 (versão corrigida): RN05, RN08 (P)
- Contexto do CRUD (Features de outros integrantes):
  - Criar:     RF-25293
  - Consultar: RF-25294 (CA 25349, CA 25350)
  - Atualizar: RF-25295

Ator:
- Usuário com perfil "Editor" (pode visualizar e editar Atas)

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o perfil "Editor".

Dados de teste (fictícios):
- Título: "Ata CT-25296-01"
- Tipo de assembleia: "Ordinária"
- Conteúdo: "Pauta: prestação de contas."
- Novo título (edição): "Ata CT-25296-01 revisada"

Resultados esperados:
- Cadastro: mensagem "Ata salva com sucesso." e a Ata aparece na listagem
  com título, data de criação, tipo de assembleia e status "Rascunho".
- Filtro por tipo: só aparecem Atas do tipo escolhido.
- Edição: a listagem mostra o novo título.
- Exclusão: mensagem "Ata excluída com sucesso." e a Ata some da listagem.
'''

# 🟢 [FP] - FLUXO PRINCIPAL: CADASTRAR E CONSULTAR ATA
# ---------------------------------------------------------------

# O ator acessa a listagem de Atas e seleciona "Nova ata".

# O sistema exibe a página "Nova ata" com os campos:
# - Título
# - Tipo de assembleia (Ordinária ou Extraordinária)
# - Conteúdo
# - Status (Rascunho ou Oficializada)
# - Botão "Salvar"

# O ator preenche os campos com os dados de teste, mantém o status
# "Rascunho" e seleciona "Salvar". [RN1]

# O sistema salva a Ata, volta para a listagem e exibe a mensagem
# "Ata salva com sucesso.".

# O ator verifica que a Ata está na listagem com título, data de criação,
# tipo de assembleia e status "Rascunho".


# 🟠 [A1] - FILTRAR ATAS POR TIPO E PERÍODO
# ---------------------------------------------------------------

# Existem a Ata "Ata CT-25296-01" (Ordinária) e outra Ata Extraordinária.

# O ator escolhe o tipo "Ordinária" no filtro e seleciona "Filtrar".

# O sistema exibe somente a Ata "Ata CT-25296-01".

# O ator informa um período (data inicial e data final) que não contém a
# data de criação das Atas e seleciona "Filtrar".

# O sistema não exibe nenhuma Ata.


# 🟠 [A2] - EDITAR ATA
# ---------------------------------------------------------------

# O ator seleciona "Editar" na linha da Ata "Ata CT-25296-01".

# O sistema exibe a página "Editar ata" com os campos preenchidos.

# O ator altera o título para "Ata CT-25296-01 revisada" e seleciona
# "Salvar".

# O sistema exibe a mensagem "Ata salva com sucesso." e a listagem mostra
# o novo título.


# 🟠 [A3] - EXCLUIR ATA NÃO OFICIALIZADA
# ---------------------------------------------------------------

# O ator seleciona "Excluir" na linha da Ata com status "Rascunho".

# O sistema pergunta se o ator deseja realmente excluir a Ata.

# O ator confirma.

# O sistema exclui a Ata e exibe a mensagem "Ata excluída com sucesso.".

# O ator verifica que a Ata não está mais na listagem. [RN2]


# 🟣 [RN1] CAMPOS OBRIGATÓRIOS
# ---------------------------------------------------------------

# Título, tipo de assembleia e conteúdo são obrigatórios. A data de
# criação é preenchida pelo sistema.

# 🟣 [RN2] EXCLUSÃO SOMENTE DE ATA EM RASCUNHO (P)
# ---------------------------------------------------------------

# Só pode ser excluída a Ata com status "Rascunho". Atas oficializadas
# são tratadas em CT-25296-03. Proposta para a Q02.
