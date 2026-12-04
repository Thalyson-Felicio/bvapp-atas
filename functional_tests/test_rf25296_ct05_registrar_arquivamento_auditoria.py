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

from selenium.webdriver.common.by import By

from functional_tests.base import AtasFunctionalTest


class RegistrarArquivamentoAuditoriaTest(AtasFunctionalTest):
    """Testes funcionais do cenário CT-25296-05 - Registrar arquivamento na auditoria."""

    def setUp(self) -> None:
        super().setUp()
        # Pré-condição: "Maria Souza" entrou como "Editor" e existe a Ata oficializada.
        self._entrar(nome="Maria Souza", perfil="Editor")
        self._cadastrar_ata("Ata CT-25296-05", tipo="Ordinária", status="Oficializada")

    def test_fp_registrar_arquivamento(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: O arquivamento aparece na auditoria."""
        # O ator arquiva a Ata "Ata CT-25296-05" (conforme CT-25296-02).
        self._arquivar("Ata CT-25296-05")

        # O ator seleciona "Auditoria" no menu.
        self._click("menu_auditoria")

        # O sistema exibe a página "Auditoria" com uma tabela de registros.
        self.assertEqual(self._find("page_heading").text, "Auditoria")
        registros = self._find("lista_auditoria").find_elements(By.CSS_SELECTOR, "tbody tr")
        self.assertEqual(len(registros), 1)

        # O ator verifica que existe um registro com o usuário "Maria Souza", a
        # data/hora, a ação "Arquivamento" e a Ata "Ata CT-25296-05".
        usuario, data_hora, acao, ata = [c.text for c in registros[0].find_elements(By.TAG_NAME, "td")]
        self.assertEqual(usuario, "Maria Souza")
        self.assertNotEqual(data_hora, "")
        self.assertEqual(acao, "Arquivamento")
        self.assertEqual(ata, "Ata CT-25296-05")

    # 🟣 [RN1] AUDITORIA DO ARQUIVAMENTO - verificado em [FP]. O formato da
    # data/hora não é definido em RF-25310, por isso só se verifica que existe.
