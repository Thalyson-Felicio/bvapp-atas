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

from datetime import date

from selenium.webdriver.common.by import By

from functional_tests.base import AtasFunctionalTest


class ArquivarAtaOficializadaTest(AtasFunctionalTest):
    """Testes funcionais do cenário CT-25296-02 - Arquivar ata oficializada."""

    def setUp(self) -> None:
        super().setUp()
        # Pré-condição: o ator entrou como "Editor" e existe a Ata oficializada.
        self._entrar(perfil="Editor")
        self._cadastrar_ata("Ata CT-25296-02", tipo="Extraordinária", status="Oficializada")

    def test_fp_arquivar_ata(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: Arquivar ata e verificar que ela sai da listagem."""
        # O ator acessa a listagem de Atas.
        self._abrir("listar")

        # O sistema exibe a Ata "Ata CT-25296-02" com status "Oficializada" e a
        # opção "Arquivar".
        self.assertIn("Oficializada", self._linha("Ata CT-25296-02").text)
        self.assertIn("Arquivar", self._botoes_da_linha("Ata CT-25296-02"))

        # O ator seleciona "Arquivar".
        self._linha("Ata CT-25296-02").find_element(By.XPATH, ".//button[.='Arquivar']").click()

        # O sistema altera o status da Ata para "Arquivada" e exibe a mensagem
        # "Ata arquivada com sucesso.".
        self._esperar_mensagem("Ata arquivada com sucesso.")

        # O ator verifica que a Ata não aparece mais na listagem.
        self.assertNotIn("Ata CT-25296-02", self._find("lista_atas").text)

        # O ator filtra pelo tipo "Extraordinária" e a Ata arquivada também não aparece.
        self._filtrar(tipo="Extraordinária")
        self.assertNotIn("Ata CT-25296-02", self._find("lista_atas").text)

    def test_a1_consultar_atas_arquivadas(self) -> None:
        """🟠 [A1] - CONSULTAR ATAS ARQUIVADAS: A ata aparece pelo status "Arquivada" com os mesmos dados."""
        self._cadastrar_ata("Ata ativa", tipo="Ordinária", status="Oficializada")
        self._arquivar("Ata CT-25296-02")

        # O ator escolhe o status "Arquivada" no filtro e seleciona "Filtrar".
        self._filtrar(status="Arquivada")

        # O sistema exibe a Ata com status "Arquivada", com o mesmo título, a
        # mesma data de criação e o mesmo tipo.
        linha = self._linha("Ata CT-25296-02").text
        self.assertIn("Arquivada", linha)
        self.assertIn(date.today().strftime("%d/%m/%Y"), linha)
        self.assertIn("Extraordinária", linha)

        # Somente as Atas arquivadas são exibidas. [RN4]
        self.assertNotIn("Ata ativa", self._find("lista_atas").text)

    def test_rn1_somente_ata_oficializada_pode_ser_arquivada(self) -> None:
        """🟣 [RN1] - SOMENTE ATA OFICIALIZADA PODE SER ARQUIVADA: Ata em rascunho não tem a opção."""
        self._cadastrar_ata("Ata em rascunho", status="Rascunho")
        self._abrir("listar")

        self.assertNotIn("Arquivar", self._botoes_da_linha("Ata em rascunho"))

    # 🟣 [RN2] O ARQUIVAMENTO ALTERA SOMENTE O STATUS - verificado em [A1].
    # 🟣 [RN3] ATA ARQUIVADA FORA DA LISTAGEM - verificado em [FP].
    # 🟣 [RN4] CONSULTA PELO STATUS "ARQUIVADA" - verificado em [A1].
