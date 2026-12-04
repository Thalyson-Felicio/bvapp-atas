'''
CT-25296-04 - Impedir arquivamento sem permissão

Objetivo: Verificar que o usuário que só pode visualizar Atas não consegue
arquivar uma Ata e que o status da Ata não muda.

Requisitos:
- RF-25296 (versão corrigida): CA05; RN01; US 25296-N2
- Origem no backlog: US 25363
- Relacionado: US 25360 (oculta a edição para quem não tem permissão)

Ator:
- Usuário com perfil "Leitor" (só pode visualizar Atas)

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o perfil "Leitor".
- Existe a Ata "Ata CT-25296-04", tipo "Ordinária", status "Oficializada".

Dados de teste (fictícios):
- "Ata CT-25296-04", tipo "Ordinária", status "Oficializada".

Resultados esperados:
- As opções "Arquivar", "Editar", "Excluir" e "Nova ata" não aparecem.
- A requisição direta de arquivamento é recusada (código 403) com a
  mensagem "Você não tem permissão para arquivar atas.".
- A Ata continua com status "Oficializada".
'''

# 🟢 [FP] - FLUXO PRINCIPAL: OPÇÃO DE ARQUIVAR NÃO EXIBIDA
# ---------------------------------------------------------------

# O ator acessa a listagem de Atas.

# O sistema exibe a Ata "Ata CT-25296-04" com status "Oficializada".

# O ator verifica que não existe a opção "Arquivar" nem as opções de
# edição. [RN1]


# 🟠 [A1] - ARQUIVAMENTO POR REQUISIÇÃO DIRETA
# ---------------------------------------------------------------

# Sem usar as telas, o ator envia ao sistema uma requisição de
# arquivamento da Ata "Ata CT-25296-04".

# O sistema recusa a requisição (código 403) e informa
# "Você não tem permissão para arquivar atas.". [RN1]

# O ator acessa a listagem e verifica que a Ata continua com status
# "Oficializada".


# 🟣 [RN1] PERMISSÃO PARA ARQUIVAR
# ---------------------------------------------------------------

# Arquivar uma Ata exige permissão para visualizar e editar Atas (perfil
# "Editor"). Para o perfil "Leitor" a opção fica oculta, como na
# US 25360. Proposta para a Q07.
