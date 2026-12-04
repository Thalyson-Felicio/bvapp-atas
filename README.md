# bvapp-atas — Testes automatizados do RF-25296 (Arquivamento/Exclusão de Atas)

Mini projeto individual das aulas **06 e 06B — Engenharia de Testes**. Ele implementa, com TDD, um back-end e um
front-end simples para a Feature **25296 — Arquivamento/Exclusão de Atas**, do Epic **25283 — Gestão de Atas de
Assembleia** do BVapp, e automatiza os cenários de teste com Selenium.

| | |
|---|---|
| **Autoria** | Thalyson Felicio de Moura |
| **Feature sob responsabilidade** | 25296 — Arquivamento/Exclusão de Atas |
| **Fonte dos requisitos** | Backlog do OpenProject exportado em 06/11/2026 |
| **Modelo dos testes** | `test_UCS001_manter_produtos.py` (specs do professor) e Aula 06 |
| **Tecnologias** | Python, Django, Selenium WebDriver, Faker |
| **Armazenamento** | Arquivo JSON (`dados/atas.json`), sem banco de dados |

---

## 1. Como executar

Requisitos: Python 3.12 ou superior e o Firefox (ou o Chrome). O Selenium Manager baixa o driver do navegador
automaticamente na primeira execução, por isso é preciso ter internet nesse momento.

```bash
# 1. Criar o ambiente virtual e instalar as dependências
python3 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install "django>=5.2,<6.0" selenium faker   # ou: uv sync

# 2. Rodar o sistema e acessar http://localhost:8000
python manage.py runserver

# 3. Rodar todos os testes (unitários + funcionais)
python manage.py test

# Somente os testes unitários
python manage.py test atas

# Somente os testes funcionais (Selenium)
python manage.py test functional_tests

# Um cenário específico
python manage.py test functional_tests.test_rf25296_ct02_arquivar_ata_oficializada
```

Variáveis de ambiente dos testes funcionais (as mesmas do exemplo do professor):

| Variável | Padrão | Uso |
|---|---|---|
| `SELENIUM_BROWSER` | `firefox` | `firefox` ou `chrome` |
| `SELENIUM_HEADLESS` | `true` | `false` para ver o navegador abrindo |
| `SELENIUM_TIMEOUT` | `10` | tempo de espera do `WebDriverWait`, em segundos |

Exemplo, para a demonstração: `SELENIUM_HEADLESS=false python manage.py test functional_tests`.

Os testes não usam o arquivo `dados/atas.json`: cada teste cria um arquivo JSON temporário.

### Uso do sistema

1. Em **Entrar**, informe um nome e o perfil: **Editor** (visualiza e edita) ou **Leitor** (só visualiza).
2. Em **Nova ata**, cadastre uma ata com status "Rascunho" ou "Oficializada".
3. Na listagem, a ata em rascunho pode ser **editada** ou **excluída**; a oficializada pode ser **arquivada**.
4. Para ver as arquivadas, escolha o status **Arquivada** no filtro.
5. Em **Auditoria**, veja os arquivamentos realizados.

---

## 2. Estrutura do projeto

```
bvapp-atas/
├── pyproject.toml                # dependências (Django, Selenium, Faker)
├── manage.py
├── config/                       # configuração do projeto Django
│   ├── settings.py               # ATAS_ARQUIVO: caminho do arquivo JSON
│   └── urls.py
├── atas/                         # aplicação Django do módulo de Atas
│   ├── repositorio.py            # leitura e gravação das atas e da auditoria no JSON
│   ├── views.py                  # entrar, listagem, nova, editar, excluir, arquivar, auditoria
│   ├── urls.py
│   ├── context_processors.py     # usuário e permissão de edição nos templates
│   ├── tests.py                  # testes unitários (ciclo interno do TDD)
│   └── templates/atas/           # base, entrar, lista, form, auditoria
├── functional_tests/             # testes funcionais com Selenium (ciclo externo do TDD)
│   ├── base.py                   # ROUTES, LOCATORS, build_driver() e helpers
│   └── test_rf25296_ctNN_<descricao>.py   # um arquivo por cenário (CT-25296-01 a 05)
├── dados/                        # atas.json, criado ao usar o sistema (fora do git)
└── docs/
    └── requisitos/
        └── RF-25296-arquivamento-exclusao-atas.md   # análise e correção dos requisitos
```

**Formato de cada cenário.** O arquivo começa com uma docstring com identificador e título, objetivo,
requisitos, ator, **autoria**, pré-condições, dados de teste e resultados esperados. Cada bloco do cenário é um
método de teste cuja docstring é o título do bloco, como no exemplo do professor:

```python
def test_fp_arquivar_ata(self) -> None:
    """🟢 [FP] - FLUXO PRINCIPAL: Arquivar ata e verificar que ela sai da listagem."""
    # O ator acessa a listagem de Atas.
    self._abrir("listar")
    ...
```

- `🟢 [FP]` fluxo principal, `🟠 [A#]` fluxos alternativos, `🟣 [RN#]` regras de negócio.

---

## 3. Desenvolvimento com TDD

Cada cenário seguiu o mesmo ciclo, com um commit por etapa (veja o `git log`):

1. `test:` teste funcional do cenário → rodar → **falha**;
2. `test:` testes unitários do comportamento → rodar → **falham**;
3. `feat:` implementação mínima → rodar → **todos passam**;
4. `refactor:` melhoria do código sem mudar o comportamento → rodar → **continuam passando**.

---

## 4. Requisitos: análise e correção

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

## 5. Cenários de teste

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

## 6. Dúvidas em aberto e respostas propostas

As questões estão na seção 5 do documento de requisitos. Para o sistema de demonstração funcionar, algumas
receberam uma resposta **proposta (P)**, listada na seção 5.1 do mesmo documento (ex.: status "Rascunho",
"Oficializada" e "Arquivada"; perfis "Editor" e "Leitor"; exclusão permitida só em "Rascunho").
