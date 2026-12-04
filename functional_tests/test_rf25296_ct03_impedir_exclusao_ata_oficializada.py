'''
CT-25296-03 - Impedir exclusão de ata oficializada

Objetivo: Verificar que uma Ata oficializada não pode ser excluída, nem pela
interface nem por requisição direta ao sistema, e que a proteção continua
depois que a Ata é arquivada.

Requisitos:
- RF-25296 (versão corrigida): CA01, CA07 (P); RN05, RN06 (P)
- Origem no backlog: CA 25361, US 25364

Ator:
- Usuário com perfil "Editor"

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o perfil "Editor".
- Existe a Ata "Ata CT-25296-03", tipo "Ordinária", status "Oficializada".

Dados de teste (fictícios):
- "Ata CT-25296-03", tipo "Ordinária", status "Oficializada".

Resultados esperados:
- A opção "Excluir" não aparece para a Ata oficializada.
- A requisição direta de exclusão é recusada (código 403) com a mensagem
  "Atas oficializadas não podem ser excluídas.".
- A Ata continua existindo, com o mesmo status.
'''

# 🟢 [FP] - FLUXO PRINCIPAL: OPÇÃO DE EXCLUIR NÃO EXIBIDA
# ---------------------------------------------------------------

# O ator acessa a listagem de Atas.

# O sistema exibe a Ata "Ata CT-25296-03" com status "Oficializada".

# O ator verifica que não existe a opção "Excluir" na linha dessa Ata.
# [RN1]


# 🟠 [A1] - EXCLUSÃO POR REQUISIÇÃO DIRETA
# ---------------------------------------------------------------

# Sem usar as telas, o ator envia ao sistema uma requisição de exclusão da
# Ata "Ata CT-25296-03".

# O sistema recusa a requisição (código 403) e informa
# "Atas oficializadas não podem ser excluídas.". [RN1]

# O ator acessa a listagem e verifica que a Ata continua lá, com status
# "Oficializada".


# 🟠 [A2] - EXCLUSÃO DE ATA ARQUIVADA
# ---------------------------------------------------------------

# O ator arquiva a Ata "Ata CT-25296-03" (conforme CT-25296-02).

# O ator envia ao sistema uma requisição de exclusão dessa Ata.

# O sistema recusa a requisição (código 403). [RN2]

# Com o filtro de status "Arquivada", a Ata continua sendo exibida.


# 🟣 [RN1] ATA OFICIALIZADA NÃO PODE SER EXCLUÍDA
# ---------------------------------------------------------------

# Nenhum usuário pode excluir uma Ata com status "Oficializada", por
# nenhum meio (interface ou requisição direta).

# 🟣 [RN2] PROTEÇÃO CONTINUA APÓS O ARQUIVAMENTO (P)
# ---------------------------------------------------------------

# Uma Ata arquivada também não pode ser excluída. Proposta para a Q04.
