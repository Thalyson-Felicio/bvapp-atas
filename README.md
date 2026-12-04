# bvapp-atas — Cenários de teste do RF-25296 (Arquivamento/Exclusão de Atas)

Mini projeto individual do **Laboratório 06 — Engenharia de Testes**, que organiza os cenários de teste da
Feature **25296 — Arquivamento/Exclusão de Atas**, do Epic **25283 — Gestão de Atas de Assembleia** do BVapp.

| | |
|---|---|
| **Autoria** | Thalyson Felicio de Moura |
| **Feature sob responsabilidade** | 25296 — Arquivamento/Exclusão de Atas |
| **Fonte dos requisitos** | Backlog do OpenProject exportado em 06/11/2026 |
| **Modelo dos cenários** | Exemplo "UC001 — Manter produtos" (Aula 06) |
| **Estrutura de pastas** | Estrutura do projeto `bvapp-didatico` (Aula 06) |

> **Etapa atual (Aula 06B).** Os cenários foram revisados (12 → 5, sem repetir o que o CRUD já cobre) e serão
> automatizados com TDD: teste funcional falhando → implementação → teste passando → refatoração.

---

## 1. Estrutura do projeto

```
bvapp-atas/
├── pyproject.toml                # dependências (Django, Selenium)
├── manage.py                     # entrada dos comandos do Django
├── config/                       # configuração global do projeto Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py                   # nenhuma rota definida ainda
│   ├── asgi.py
│   └── wsgi.py
├── functional_tests/             # cenários de teste (observam o sistema pelo navegador)
│   ├── __init__.py
│   └── test_rf25296_ctNN_<descricao>.py   # um arquivo por cenário (CT-25296-01 a 05)
├── atas/                         # aplicação Django do módulo de Atas
│   ├── __init__.py
│   ├── apps.py
│   ├── views.py                  # sem implementação
│   ├── tests.py                  # reservado para os testes internos
│   └── templates/atas/
└── docs/
    └── requisitos/
        └── RF-25296-arquivamento-exclusao-atas.md   # análise e correção dos requisitos
```

**Convenção de nomes.** Seguindo a Aula 06, o nome de cada arquivo combina o identificador do requisito
(`rf25296`), o identificador do cenário (`ctNN`) e uma descrição. Os identificadores são os IDs do backlog,
sem numeração paralela.

**Formato de cada cenário** (baseado no UC001 da Aula 06 e nos campos pedidos no Laboratório 06):

- docstring de cabeçalho: identificador e título, objetivo, requisitos relacionados, ator, **autoria**,
  pré-condições, **dados de teste e resultados esperados**, dúvidas registradas;
- `🟢 [FP]` fluxo principal, `🟠 [A#]` fluxos alternativos, `🟣 [RN#]` regras de negócio;
- `❓ [Q#]` dúvidas: regras ausentes ou contraditórias, registradas para esclarecimento, **sem inventar regra**.

---

## 2. Requisitos: análise e correção

O professor pediu que os requisitos vagos ou errados fossem analisados e corrigidos. A análise da Feature 25296
está em [`docs/requisitos/RF-25296-arquivamento-exclusao-atas.md`](docs/requisitos/RF-25296-arquivamento-exclusao-atas.md),
com:

1. o texto original do backlog;
2. 16 problemas encontrados (clareza, completude, consistência, testabilidade);
3. a versão corrigida da Feature, dos critérios de aceitação e das histórias de usuário;
4. a rastreabilidade problema → correção;
5. 13 questões pendentes para os stakeholders;
6. o impacto em Features de outros integrantes (25294, 25295, 25310), sem alterar o texto delas;
7. o texto pronto para atualizar o OpenProject.

Cada correção está classificada como **R** (reescrita, sem mudança de significado), **D** (derivada de outro
item do backlog) ou **P** (proposta que ainda precisa de validação).

---

## 3. Cenários de teste

Seguindo a orientação da última revisão, cada cenário trata de um comportamento diferente. As operações do CRUD
ficam como fluxos alternativos de um único cenário, e os antigos cenários que repetiam partes do CRUD ou do
arquivamento foram reunidos.

| ID | Cenário | Fluxos | Requisitos (versão corrigida) | Origem no backlog |
|---|---|---|---|---|
| CT-25296-01 | Manter ata | FP cadastrar e consultar · A1 filtrar por tipo e período · A2 editar · A3 excluir ata não oficializada | RN08 (P) | Título da Feature + RF-25293/25294/25295 |
| CT-25296-02 | Arquivar ata oficializada | FP arquivar · A1 consultar arquivadas pelo status | CA02–CA04; RN01–RN04 | 25362, 25363 |
| CT-25296-03 | Impedir exclusão de ata oficializada | FP opção oculta · A1 requisição direta · A2 ata arquivada | CA01, CA07 (P); RN05, RN06 (P) | 25361, 25364 |
| CT-25296-04 | Impedir arquivamento sem permissão | FP opção oculta · A1 requisição direta | CA05; RN01 | 25363, 25360 |
| CT-25296-05 | Registrar arquivamento na auditoria | FP registro na auditoria | CA06; RN07 | 25408, 25409 |

### Cenários antigos → novos

| Antigos | Novo |
|---|---|
| CT-01 (ciclo completo), CT-04 (filtros), CT-12 (excluir não oficializada) | CT-25296-01 |
| CT-02, CT-03, CT-05, CT-06 (arquivar, ocultar, consultar, preservar dados) | CT-25296-02 |
| CT-07, CT-08, CT-11 (exclusão pela interface, por requisição, após arquivar) | CT-25296-03 |
| CT-09 | CT-25296-04 |
| CT-10 | CT-25296-05 |

### Rastreabilidade: itens do backlog → cenários

| Item do backlog | Cenários |
|---|---|
| CA 25361 — proibir exclusão de ata oficializada | CT-03 |
| CA 25362 — arquivamento, ocultação e busca avançada | CT-02 |
| US 25363 — arquivar ata oficializada | CT-02, CT-04 |
| US 25364 — impedir exclusão definitiva | CT-03 |
| CA 25408 / 25409 — auditoria (RF-25310) | CT-05 |

---

## 4. Dúvidas em aberto e respostas propostas

As questões estão na seção 5 do documento de requisitos. Para o sistema de demonstração funcionar, algumas
receberam uma resposta **proposta (P)**, listada na seção 5.1 do mesmo documento (ex.: status "Rascunho",
"Oficializada" e "Arquivada"; perfis "Editor" e "Leitor"; exclusão permitida só em "Rascunho").
