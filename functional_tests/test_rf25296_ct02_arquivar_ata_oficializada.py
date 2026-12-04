'''
CT-25296-02 - Arquivar ata oficializada

Objetivo: Verificar que o usuário com permissão para editar Atas consegue
arquivar uma Ata oficializada, que a Ata arquivada sai da listagem e que ela
continua disponível pelo filtro de status "Arquivada", com os mesmos dados.

Requisitos:
- RF-25296 (versão corrigida): CA02, CA03, CA04; RN01, RN02, RN03, RN04
- Origem no backlog: CA 25362, US 25363

Ator:
- Usuário com perfil "Editor"

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o perfil "Editor".
- Existe a Ata "Ata CT-25296-02", tipo "Extraordinária", com status
  "Oficializada".

Dados de teste (fictícios):
- "Ata CT-25296-02", tipo "Extraordinária", status "Oficializada".

Resultados esperados:
- Mensagem "Ata arquivada com sucesso.".
- A Ata não aparece na listagem nem no filtro por tipo.
- Com o filtro de status "Arquivada", a Ata aparece com o mesmo título, a
  mesma data de criação, o mesmo tipo e o status "Arquivada".
'''

# 🟢 [FP] - FLUXO PRINCIPAL: ARQUIVAR ATA
# ---------------------------------------------------------------

# O ator acessa a listagem de Atas.

# O sistema exibe a Ata "Ata CT-25296-02" com status "Oficializada" e a
# opção "Arquivar".

# O ator seleciona "Arquivar". [RN1]

# O sistema altera o status da Ata para "Arquivada" e exibe a mensagem
# "Ata arquivada com sucesso.". [RN2]

# O ator verifica que a Ata não aparece mais na listagem. [RN3]

# O ator filtra pelo tipo "Extraordinária".

# O sistema também não exibe a Ata arquivada. [RN3]


# 🟠 [A1] - CONSULTAR ATAS ARQUIVADAS
# ---------------------------------------------------------------

# O ator escolhe o status "Arquivada" no filtro e seleciona "Filtrar".

# O sistema exibe a Ata "Ata CT-25296-02" com status "Arquivada", com o
# mesmo título, a mesma data de criação e o mesmo tipo. [RN2][RN4]


# 🟣 [RN1] SOMENTE ATA OFICIALIZADA PODE SER ARQUIVADA (P)
# ---------------------------------------------------------------

# A opção "Arquivar" só aparece para Atas com status "Oficializada"
# (título da US 25363). Proposta para a Q03.

# 🟣 [RN2] O ARQUIVAMENTO ALTERA SOMENTE O STATUS
# ---------------------------------------------------------------

# Título, data de criação, tipo de assembleia e conteúdo continuam os
# mesmos.

# 🟣 [RN3] ATA ARQUIVADA FORA DA LISTAGEM
# ---------------------------------------------------------------

# A Ata arquivada não aparece na listagem nem nos filtros por tipo e por
# período.

# 🟣 [RN4] CONSULTA PELO STATUS "ARQUIVADA"
# ---------------------------------------------------------------

# Com o status "Arquivada" selecionado, o sistema exibe somente as Atas
# arquivadas. Proposta para a Q13.
