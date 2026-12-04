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

from selenium.webdriver.common.by import By

from functional_tests.base import LOCATORS, AtasFunctionalTest

# A Ata do cenário é a primeira cadastrada no arquivo temporário do teste.
ARQUIVAR_ATA = "/atas/1/arquivar/"


class ImpedirArquivamentoSemPermissaoTest(AtasFunctionalTest):
    """Testes funcionais do cenário CT-25296-04 - Impedir arquivamento sem permissão."""

    def setUp(self) -> None:
        super().setUp()
        # Pré-condição: um Editor cadastra a Ata oficializada e depois o ator
        # entra no sistema com o perfil "Leitor".
        self._entrar(nome="Maria Souza", perfil="Editor")
        self._cadastrar_ata("Ata CT-25296-04", tipo="Ordinária", status="Oficializada")
        self._entrar(nome="João Lima", perfil="Leitor")

    def test_fp_opcao_arquivar_nao_exibida(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: O perfil "Leitor" não vê a opção de arquivar."""
        # O ator acessa a listagem de Atas.
        self._abrir("listar")

        # O sistema exibe a Ata "Ata CT-25296-04" com status "Oficializada".
        self.assertIn("Oficializada", self._linha("Ata CT-25296-04").text)

        # O ator verifica que não existe a opção "Arquivar" nem as opções de edição.
        self.assertNotIn("Arquivar", self._botoes_da_linha("Ata CT-25296-04"))
        self.assertNotIn("Excluir", self._botoes_da_linha("Ata CT-25296-04"))
        self.assertEqual(self._linha("Ata CT-25296-04").find_elements(By.LINK_TEXT, "Editar"), [])
        self.assertEqual(self.driver.find_elements(*LOCATORS["menu_nova"]), [])

    def test_a1_arquivamento_por_requisicao_direta(self) -> None:
        """🟠 [A1] - ARQUIVAMENTO POR REQUISIÇÃO DIRETA: O sistema recusa e o status não muda."""
        # Sem usar as telas, o ator envia ao sistema uma requisição de arquivamento.
        codigo, texto = self._requisicao_direta(ARQUIVAR_ATA)

        # O sistema recusa a requisição (código 403) e informa
        # "Você não tem permissão para arquivar atas.".
        self.assertEqual(codigo, 403)
        self.assertIn("Você não tem permissão para arquivar atas.", texto)

        # O ator acessa a listagem e verifica que a Ata continua com status "Oficializada".
        self._abrir("listar")
        self.assertIn("Oficializada", self._linha("Ata CT-25296-04").text)

    # 🟣 [RN1] PERMISSÃO PARA ARQUIVAR (P) - verificado em [FP] e [A1].
