"""
Testes unitários da aplicação "atas" (ciclo interno do TDD, Aula 06).

Verificam o repositório JSON e as respostas das views, sem navegador.
Cada teste usa um arquivo JSON temporário.

Autoria:
- Thalyson Felicio de Moura
"""

import tempfile
from datetime import date
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from atas import repositorio


class ArquivoTemporarioMixin:
    """Troca o arquivo de dados por um arquivo temporário em cada teste."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        ajuste = override_settings(ATAS_ARQUIVO=Path(pasta.name) / "atas.json")
        ajuste.enable()
        self.addCleanup(ajuste.disable)


# ----------------------------------------------------------------------
# CT-25296-01 - Manter ata
# ----------------------------------------------------------------------


class RepositorioManterAtaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def test_listar_sem_arquivo_retorna_lista_vazia(self):
        self.assertEqual(repositorio.listar(), [])

    def test_criar_ata_salva_no_arquivo_com_data_de_hoje(self):
        ata = repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        self.assertEqual(ata["id"], 1)
        self.assertEqual(ata["data_criacao"], date.today().isoformat())
        self.assertEqual(repositorio.buscar(1)["titulo"], "Ata 1")

    def test_ids_sao_sequenciais(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")
        ata = repositorio.criar("Ata 2", "Ordinária", "Pauta", "Rascunho")

        self.assertEqual(ata["id"], 2)

    def test_filtrar_por_tipo(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")
        repositorio.criar("Ata 2", "Extraordinária", "Pauta", "Rascunho")

        titulos = [a["titulo"] for a in repositorio.listar(tipo="Ordinária")]

        self.assertEqual(titulos, ["Ata 1"])

    def test_filtrar_por_periodo(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        fora = repositorio.listar(data_inicial=date(2000, 1, 1), data_final=date(2000, 12, 31))
        dentro = repositorio.listar(data_inicial=date.today(), data_final=date.today())

        self.assertEqual(fora, [])
        self.assertEqual(len(dentro), 1)

    def test_atualizar_ata(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        repositorio.atualizar(1, "Ata 1 revisada", "Ordinária", "Pauta nova", "Oficializada")

        ata = repositorio.buscar(1)
        self.assertEqual(ata["titulo"], "Ata 1 revisada")
        self.assertEqual(ata["status"], "Oficializada")

    def test_excluir_ata_em_rascunho(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        self.assertTrue(repositorio.excluir(1))
        self.assertIsNone(repositorio.buscar(1))


class ViewsManterAtaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def entrar(self, perfil="Editor"):
        self.client.post("/entrar/", {"nome": "Maria Souza", "perfil": perfil})

    def test_listagem_exige_entrada(self):
        resposta = self.client.get("/atas/")

        self.assertRedirects(resposta, "/entrar/", fetch_redirect_response=False)

    def test_entrar_guarda_usuario_e_redireciona_para_listagem(self):
        resposta = self.client.post("/entrar/", {"nome": "Maria Souza", "perfil": "Editor"})

        self.assertRedirects(resposta, "/atas/", fetch_redirect_response=False)
        self.assertEqual(self.client.session["usuario"], {"nome": "Maria Souza", "perfil": "Editor"})

    def test_nova_ata_salva_e_redireciona(self):
        self.entrar()

        resposta = self.client.post("/atas/nova/", {
            "titulo": "Ata 1", "tipo": "Ordinária", "conteudo": "Pauta", "status": "Rascunho",
        })

        self.assertRedirects(resposta, "/atas/", fetch_redirect_response=False)
        self.assertEqual(repositorio.buscar(1)["titulo"], "Ata 1")

    def test_nova_ata_sem_titulo_nao_salva(self):
        self.entrar()

        resposta = self.client.post("/atas/nova/", {
            "titulo": "", "tipo": "Ordinária", "conteudo": "Pauta", "status": "Rascunho",
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(repositorio.listar(), [])

    def test_listagem_mostra_ata_com_data_formatada(self):
        self.entrar()
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        resposta = self.client.get("/atas/")

        self.assertContains(resposta, "Ata 1")
        self.assertContains(resposta, date.today().strftime("%d/%m/%Y"))

    def test_excluir_ata_em_rascunho(self):
        self.entrar()
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        resposta = self.client.post("/atas/1/excluir/")

        self.assertRedirects(resposta, "/atas/", fetch_redirect_response=False)
        self.assertIsNone(repositorio.buscar(1))
