'''
CT-25296-05 - Registrar arquivamento na auditoria

Objetivo: Verificar que o arquivamento de uma Ata gera um registro na
auditoria com o usuário responsável, a data/hora, a ação e a Ata afetada.

Requisitos:
- RF-25296 (versão corrigida): CA06; RN07
- Origem no backlog: RF-25310 (CA 25408, CA 25409)

Ator:
- Usuário com perfil "Editor"

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o nome "Maria Souza" e o perfil "Editor".
- Existe a Ata "Ata CT-25296-05", tipo "Ordinária", status "Oficializada".

Dados de teste (fictícios):
- Usuário: "Maria Souza".
- "Ata CT-25296-05", tipo "Ordinária", status "Oficializada".

Resultados esperados:
- A página "Auditoria" exibe um registro com:
  - usuário: "Maria Souza";
  - data/hora do arquivamento;
  - ação: "Arquivamento";
  - ata: "Ata CT-25296-05".
'''

# 🟢 [FP] - FLUXO PRINCIPAL: REGISTRAR ARQUIVAMENTO
# ---------------------------------------------------------------

# O ator arquiva a Ata "Ata CT-25296-05" (conforme CT-25296-02).

# O ator seleciona "Auditoria" no menu.

# O sistema exibe a página "Auditoria" com uma tabela de registros.

# O ator verifica que existe um registro com o usuário "Maria Souza", a
# data/hora, a ação "Arquivamento" e a Ata "Ata CT-25296-05". [RN1]


# 🟣 [RN1] AUDITORIA DO ARQUIVAMENTO
# ---------------------------------------------------------------

# Todo arquivamento é registrado com nome do usuário, data/hora, ação e
# Ata afetada. O formato da data/hora não é definido em RF-25310; o teste
# só verifica que ela existe.
