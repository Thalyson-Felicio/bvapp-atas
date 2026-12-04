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

    def entrar(self, perfil="Editor"):
        self.client.post("/entrar/", {"nome": "Maria Souza", "perfil": perfil})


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


# ----------------------------------------------------------------------
# CT-25296-02 - Arquivar ata oficializada
# ----------------------------------------------------------------------


class RepositorioArquivarAtaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def test_arquivar_altera_somente_o_status(self):
        original = repositorio.criar("Ata 1", "Extraordinária", "Pauta", "Oficializada")

        repositorio.arquivar(1)

        ata = repositorio.buscar(1)
        self.assertEqual(ata["status"], "Arquivada")
        for campo in ("titulo", "tipo", "conteudo", "data_criacao"):
            self.assertEqual(ata[campo], original[campo])

    def test_arquivar_ata_em_rascunho_nao_altera_status(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        self.assertFalse(repositorio.arquivar(1))
        self.assertEqual(repositorio.buscar(1)["status"], "Rascunho")

    def test_listagem_padrao_nao_mostra_arquivadas(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")
        repositorio.criar("Ata 2", "Ordinária", "Pauta", "Oficializada")
        repositorio.arquivar(1)

        titulos = [a["titulo"] for a in repositorio.listar()]

        self.assertEqual(titulos, ["Ata 2"])

    def test_filtro_arquivada_mostra_somente_arquivadas(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")
        repositorio.criar("Ata 2", "Ordinária", "Pauta", "Oficializada")
        repositorio.arquivar(1)

        titulos = [a["titulo"] for a in repositorio.listar(status="Arquivada")]

        self.assertEqual(titulos, ["Ata 1"])


class ViewsArquivarAtaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def setUp(self):
        super().setUp()
        self.entrar()

    def test_arquivar_redireciona_com_mensagem(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")

        resposta = self.client.post("/atas/1/arquivar/", follow=True)

        self.assertRedirects(resposta, "/atas/")
        self.assertContains(resposta, "Ata arquivada com sucesso.")
        self.assertEqual(repositorio.buscar(1)["status"], "Arquivada")

    def test_listagem_com_status_arquivada(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")
        repositorio.arquivar(1)

        resposta = self.client.get("/atas/", {"status": "Arquivada"})

        self.assertContains(resposta, "Ata 1")


# ----------------------------------------------------------------------
# CT-25296-03 - Impedir exclusão de ata oficializada
# ----------------------------------------------------------------------


class RepositorioImpedirExclusaoTest(ArquivoTemporarioMixin, SimpleTestCase):

    def test_nao_exclui_ata_oficializada(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")

        self.assertFalse(repositorio.excluir(1))
        self.assertEqual(repositorio.buscar(1)["status"], "Oficializada")

    def test_nao_exclui_ata_arquivada(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")
        repositorio.arquivar(1)

        self.assertFalse(repositorio.excluir(1))
        self.assertIsNotNone(repositorio.buscar(1))


class ViewsImpedirExclusaoTest(ArquivoTemporarioMixin, SimpleTestCase):

    def setUp(self):
        super().setUp()
        self.entrar()

    def test_excluir_ata_oficializada_retorna_403(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")

        resposta = self.client.post("/atas/1/excluir/")

        self.assertContains(resposta, "Atas oficializadas não podem ser excluídas.", status_code=403)
        self.assertIsNotNone(repositorio.buscar(1))

    def test_listagem_nao_mostra_excluir_para_ata_oficializada(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")

        resposta = self.client.get("/atas/")

        self.assertNotContains(resposta, "Excluir")


# ----------------------------------------------------------------------
# CT-25296-04 - Impedir arquivamento sem permissão
# ----------------------------------------------------------------------


class ViewsPerfilLeitorTest(ArquivoTemporarioMixin, SimpleTestCase):

    def setUp(self):
        super().setUp()
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")
        self.entrar(perfil="Leitor")

    def test_leitor_nao_arquiva(self):
        resposta = self.client.post("/atas/1/arquivar/")

        self.assertContains(resposta, "Você não tem permissão para arquivar atas.", status_code=403)
        self.assertEqual(repositorio.buscar(1)["status"], "Oficializada")

    def test_leitor_nao_cadastra_nem_edita(self):
        dados = {"titulo": "Ata 2", "tipo": "Ordinária", "conteudo": "Pauta", "status": "Rascunho"}

        self.assertEqual(self.client.post("/atas/nova/", dados).status_code, 403)
        self.assertEqual(self.client.post("/atas/1/editar/", dados).status_code, 403)
        self.assertEqual(repositorio.buscar(1)["titulo"], "Ata 1")

    def test_listagem_do_leitor_sem_opcoes_de_edicao(self):
        resposta = self.client.get("/atas/")

        self.assertContains(resposta, "Ata 1")
        for opcao in ("Arquivar", "Editar", "Excluir", "Nova ata"):
            self.assertNotContains(resposta, opcao)


# ----------------------------------------------------------------------
# CT-25296-05 - Registrar arquivamento na auditoria
# ----------------------------------------------------------------------


class RepositorioAuditoriaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def test_registrar_auditoria(self):
        repositorio.registrar_auditoria("Maria Souza", "Arquivamento", "Ata 1")

        registro = repositorio.listar_auditoria()[0]
        self.assertEqual(registro["usuario"], "Maria Souza")
        self.assertEqual(registro["acao"], "Arquivamento")
        self.assertEqual(registro["ata"], "Ata 1")
        self.assertTrue(registro["data_hora"])


class ViewsAuditoriaTest(ArquivoTemporarioMixin, SimpleTestCase):

    def setUp(self):
        super().setUp()
        self.entrar()

    def test_arquivar_registra_na_auditoria(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Oficializada")

        self.client.post("/atas/1/arquivar/")

        registros = repositorio.listar_auditoria()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0]["usuario"], "Maria Souza")
        self.assertEqual(registros[0]["ata"], "Ata 1")

    def test_arquivamento_recusado_nao_registra(self):
        repositorio.criar("Ata 1", "Ordinária", "Pauta", "Rascunho")

        self.client.post("/atas/1/arquivar/")

        self.assertEqual(repositorio.listar_auditoria(), [])

    def test_pagina_de_auditoria(self):
        repositorio.registrar_auditoria("Maria Souza", "Arquivamento", "Ata 1")

        resposta = self.client.get("/atas/auditoria/")

        self.assertContains(resposta, "<h1>Auditoria</h1>", html=True)
        self.assertContains(resposta, "Maria Souza")
        self.assertContains(resposta, "Arquivamento")
