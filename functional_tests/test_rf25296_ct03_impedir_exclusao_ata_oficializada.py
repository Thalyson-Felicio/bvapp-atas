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

from functional_tests.base import AtasFunctionalTest

# A Ata do cenário é a primeira cadastrada no arquivo temporário do teste.
EXCLUIR_ATA = "/atas/1/excluir/"


class ImpedirExclusaoAtaOficializadaTest(AtasFunctionalTest):
    """Testes funcionais do cenário CT-25296-03 - Impedir exclusão de ata oficializada."""

    def setUp(self) -> None:
        super().setUp()
        # Pré-condição: o ator entrou como "Editor" e existe a Ata oficializada.
        self._entrar(perfil="Editor")
        self._cadastrar_ata("Ata CT-25296-03", tipo="Ordinária", status="Oficializada")

    def test_fp_opcao_excluir_nao_exibida(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: A opção "Excluir" não aparece para a ata oficializada."""
        # O ator acessa a listagem de Atas.
        self._abrir("listar")

        # O sistema exibe a Ata "Ata CT-25296-03" com status "Oficializada".
        self.assertIn("Oficializada", self._linha("Ata CT-25296-03").text)

        # O ator verifica que não existe a opção "Excluir" na linha dessa Ata.
        self.assertNotIn("Excluir", self._botoes_da_linha("Ata CT-25296-03"))

    def test_a1_exclusao_por_requisicao_direta(self) -> None:
        """🟠 [A1] - EXCLUSÃO POR REQUISIÇÃO DIRETA: O sistema recusa e a ata continua existindo."""
        # Sem usar as telas, o ator envia ao sistema uma requisição de exclusão.
        codigo, texto = self._requisicao_direta(EXCLUIR_ATA)

        # O sistema recusa a requisição (código 403) e informa
        # "Atas oficializadas não podem ser excluídas.".
        self.assertEqual(codigo, 403)
        self.assertIn("Atas oficializadas não podem ser excluídas.", texto)

        # O ator acessa a listagem e verifica que a Ata continua lá, com status "Oficializada".
        self._abrir("listar")
        self.assertIn("Oficializada", self._linha("Ata CT-25296-03").text)

    def test_a2_exclusao_de_ata_arquivada(self) -> None:
        """🟠 [A2] - EXCLUSÃO DE ATA ARQUIVADA: A proteção continua depois do arquivamento."""
        # O ator arquiva a Ata "Ata CT-25296-03" (conforme CT-25296-02).
        self._arquivar("Ata CT-25296-03")

        # O ator envia ao sistema uma requisição de exclusão dessa Ata.
        codigo, _ = self._requisicao_direta(EXCLUIR_ATA)

        # O sistema recusa a requisição (código 403).
        self.assertEqual(codigo, 403)

        # Com o filtro de status "Arquivada", a Ata continua sendo exibida.
        self._abrir("listar")
        self._filtrar(status="Arquivada")
        self.assertIn("Arquivada", self._linha("Ata CT-25296-03").text)

    # 🟣 [RN1] ATA OFICIALIZADA NÃO PODE SER EXCLUÍDA - verificado em [FP] e [A1].
    # 🟣 [RN2] PROTEÇÃO CONTINUA APÓS O ARQUIVAMENTO (P) - verificado em [A2].
