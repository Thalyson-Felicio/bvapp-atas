'''
CT-25296-01 - Manter ata

Objetivo: Verificar que o usuário consegue cadastrar, consultar, atualizar e
excluir uma Ata, no mesmo fluxo. Só pode ser excluída a Ata que ainda não foi
oficializada (status "Rascunho").

Requisitos:
- RF-25296 (versão corrigida): RN05, RN08 (P)
- Contexto do CRUD (Features de outros integrantes):
  - Criar:     RF-25293
  - Consultar: RF-25294 (CA 25349, CA 25350)
  - Atualizar: RF-25295

Ator:
- Usuário com perfil "Editor" (pode visualizar e editar Atas)

Autoria:
- Thalyson Felicio de Moura

Pré-condições:
- O ator entrou no sistema com o perfil "Editor".

Dados de teste (fictícios):
- Título: "Ata CT-25296-01"
- Tipo de assembleia: "Ordinária"
- Conteúdo: "Pauta: prestação de contas."
- Novo título (edição): "Ata CT-25296-01 revisada"

Resultados esperados:
- Cadastro: mensagem "Ata salva com sucesso." e a Ata aparece na listagem
  com título, data de criação, tipo de assembleia e status "Rascunho".
- Filtro por tipo: só aparecem Atas do tipo escolhido.
- Edição: a listagem mostra o novo título.
- Exclusão: mensagem "Ata excluída com sucesso." e a Ata some da listagem.
'''

from datetime import date

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from functional_tests.base import AtasFunctionalTest


class ManterAtaTest(AtasFunctionalTest):
    """Testes funcionais do cenário CT-25296-01 - Manter ata."""

    def test_fp_cadastrar_e_consultar_ata(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: Cadastrar ata e consultá-la na listagem."""
        self._entrar()

        # O ator acessa a listagem de Atas e seleciona "Nova ata".
        self._click("menu_nova")

        # O sistema exibe a página "Nova ata" com os campos Título, Tipo de
        # assembleia, Conteúdo, Status e o botão "Salvar".
        self.assertEqual(self._find("page_heading").text, "Nova ata")
        for campo in ("titulo", "tipo", "conteudo", "status", "btn_salvar"):
            self.assertTrue(self._find(campo).is_displayed(), f"Campo '{campo}' não está visível.")

        # O ator preenche os campos com os dados de teste, mantém o status
        # "Rascunho" e seleciona "Salvar".
        self._fill_text("titulo", "Ata CT-25296-01")
        self._select("tipo", "Ordinária")
        self._fill_text("conteudo", "Pauta: prestação de contas.")
        self._select("status", "Rascunho")
        self._click("btn_salvar")

        # O sistema salva a Ata, volta para a listagem e exibe a mensagem
        # "Ata salva com sucesso.".
        self.assertEqual(self._find("mensagem").text, "Ata salva com sucesso.")
        self.assertEqual(self._find("page_heading").text, "Atas")

        # O ator verifica que a Ata está na listagem com título, data de
        # criação, tipo de assembleia e status "Rascunho".
        linha = self._linha("Ata CT-25296-01").text
        self.assertIn(date.today().strftime("%d/%m/%Y"), linha)
        self.assertIn("Ordinária", linha)
        self.assertIn("Rascunho", linha)

    def test_a1_filtrar_atas_por_tipo_e_periodo(self) -> None:
        """🟠 [A1] - FILTRAR ATAS POR TIPO E PERÍODO: Somente as atas do filtro aparecem."""
        self._entrar()

        # Existem a Ata "Ata CT-25296-01" (Ordinária) e outra Ata Extraordinária.
        self._cadastrar_ata("Ata CT-25296-01", tipo="Ordinária")
        self._cadastrar_ata("Ata extraordinária", tipo="Extraordinária")

        # O ator escolhe o tipo "Ordinária" no filtro e seleciona "Filtrar".
        self._filtrar(tipo="Ordinária")

        # O sistema exibe somente a Ata "Ata CT-25296-01".
        listagem = self._find("lista_atas").text
        self.assertIn("Ata CT-25296-01", listagem)
        self.assertNotIn("Ata extraordinária", listagem)

        # O ator informa um período que não contém a data de criação das
        # Atas e seleciona "Filtrar".
        self._filtrar(data_inicial="01/01/2000", data_final="31/12/2000")

        # O sistema não exibe nenhuma Ata.
        listagem = self._find("lista_atas").text
        self.assertNotIn("Ata CT-25296-01", listagem)
        self.assertNotIn("Ata extraordinária", listagem)

    def test_a2_editar_ata(self) -> None:
        """🟠 [A2] - EDITAR ATA: Alterar o título e conferir na listagem."""
        self._entrar()
        self._cadastrar_ata("Ata CT-25296-01")

        # O ator seleciona "Editar" na linha da Ata "Ata CT-25296-01".
        self._linha("Ata CT-25296-01").find_element(By.LINK_TEXT, "Editar").click()

        # O sistema exibe a página "Editar ata" com os campos preenchidos.
        self.assertEqual(self._find("page_heading").text, "Editar ata")
        self.assertEqual(self._find("titulo").get_attribute("value"), "Ata CT-25296-01")

        # O ator altera o título e seleciona "Salvar".
        self._fill_text("titulo", "Ata CT-25296-01 revisada")
        self._click("btn_salvar")

        # O sistema exibe a mensagem "Ata salva com sucesso." e a listagem
        # mostra o novo título.
        self.assertEqual(self._find("mensagem").text, "Ata salva com sucesso.")
        self.assertTrue(self._linha("Ata CT-25296-01 revisada").is_displayed())

    def test_a3_excluir_ata_nao_oficializada(self) -> None:
        """🟠 [A3] - EXCLUIR ATA NÃO OFICIALIZADA: Confirmar a exclusão e verificar a remoção."""
        self._entrar()
        self._cadastrar_ata("Ata CT-25296-01", status="Rascunho")

        # O ator seleciona "Excluir" na linha da Ata com status "Rascunho".
        self._linha("Ata CT-25296-01").find_element(By.XPATH, ".//button[.='Excluir']").click()

        # O sistema pergunta se o ator deseja realmente excluir a Ata e o ator confirma.
        self.wait.until(EC.alert_is_present()).accept()

        # O sistema exclui a Ata e exibe a mensagem "Ata excluída com sucesso.".
        self.assertEqual(self._find("mensagem").text, "Ata excluída com sucesso.")

        # O ator verifica que a Ata não está mais na listagem.
        self.assertNotIn("Ata CT-25296-01", self._find("lista_atas").text)

    def test_rn1_campos_obrigatorios(self) -> None:
        """🟣 [RN1] - CAMPOS OBRIGATÓRIOS: Não salva a ata com campos em branco."""
        self._entrar()
        self._abrir("nova")

        # O ator seleciona "Salvar" sem preencher os campos.
        self._click("btn_salvar")

        # O sistema não conclui o cadastro: a página "Nova ata" continua aberta.
        self.assertEqual(self._find("page_heading").text, "Nova ata")
        campo_invalido = self.driver.execute_script(
            "return document.querySelector('input:invalid, textarea:invalid') !== null;"
        )
        self.assertTrue(campo_invalido, "Nenhuma validação de campo obrigatório foi acionada.")

    # 🟣 [RN2] EXCLUSÃO SOMENTE DE ATA EM RASCUNHO (P)
    # A recusa da exclusão de atas oficializadas é verificada em CT-25296-03.
