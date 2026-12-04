"""
Base dos testes funcionais do RF-25296 (Arquivamento/Exclusão de Atas).

Segue o formato do exemplo do professor (test_UCS001_manter_produtos.py):
rotas e seletores centralizados, build_driver() e helpers de interação.
O servidor é iniciado pelo StaticLiveServerTestCase (Aula 06) e cada teste
usa um arquivo JSON temporário, para não misturar dados entre os testes.

Autoria:
- Thalyson Felicio de Moura
"""

import os
import tempfile
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from faker import Faker
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BROWSER = os.getenv("SELENIUM_BROWSER", "firefox").lower()
HEADLESS = os.getenv("SELENIUM_HEADLESS", "true").lower() in ("1", "true", "yes")
WAIT_TIMEOUT = int(os.getenv("SELENIUM_TIMEOUT", "10"))

# Mapeamento centralizado de rotas e seletores.
ROUTES = {
    "entrar": "/entrar/",
    "listar": "/atas/",
    "nova": "/atas/nova/",
    "auditoria": "/atas/auditoria/",
}

LOCATORS = {
    # Navegação / Menus
    "menu_listar": (By.LINK_TEXT, "Atas"),
    "menu_nova": (By.LINK_TEXT, "Nova ata"),
    "menu_auditoria": (By.LINK_TEXT, "Auditoria"),
    # Título e mensagens
    "page_heading": (By.TAG_NAME, "h1"),
    "mensagem": (By.CSS_SELECTOR, "[role='status']"),
    # Entrar
    "nome": (By.ID, "id_nome"),
    "perfil": (By.ID, "id_perfil"),
    "btn_entrar": (By.XPATH, "//button[contains(., 'Entrar')]"),
    # Formulário da ata
    "titulo": (By.ID, "id_titulo"),
    "tipo": (By.ID, "id_tipo"),
    "conteudo": (By.ID, "id_conteudo"),
    "status": (By.ID, "id_status"),
    "btn_salvar": (By.XPATH, "//button[contains(., 'Salvar')]"),
    # Listagem e filtros
    "lista_atas": (By.ID, "lista-atas"),
    "filtro_tipo": (By.ID, "id_filtro_tipo"),
    "filtro_data_inicial": (By.ID, "id_data_inicial"),
    "filtro_data_final": (By.ID, "id_data_final"),
    "filtro_status": (By.ID, "id_filtro_status"),
    "btn_filtrar": (By.XPATH, "//button[contains(., 'Filtrar')]"),
    # Auditoria
    "lista_auditoria": (By.ID, "lista-auditoria"),
}


def build_driver() -> webdriver.Remote:
    """Inicializa o WebDriver configurado (Firefox por padrão ou Chrome)."""
    if BROWSER == "chrome":
        options = webdriver.ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        return webdriver.Chrome(options=options)

    options = webdriver.FirefoxOptions()
    if HEADLESS:
        options.add_argument("-headless")
    return webdriver.Firefox(options=options)


class AtasFunctionalTest(StaticLiveServerTestCase):
    """Base comum aos cenários do RF-25296."""

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.fake = Faker("pt_BR")

    def setUp(self) -> None:
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        ajuste = override_settings(ATAS_ARQUIVO=Path(pasta.name) / "atas.json")
        ajuste.enable()
        self.addCleanup(ajuste.disable)

        self.driver = build_driver()
        self.addCleanup(self.driver.quit)
        self.wait = WebDriverWait(self.driver, WAIT_TIMEOUT)

    # ------------------------------------------------------------------
    # Helpers de interação com a interface (Selenium)
    # ------------------------------------------------------------------

    def _abrir(self, rota: str) -> None:
        self.driver.get(f"{self.live_server_url}{ROUTES[rota]}")

    def _find(self, key: str):
        return self.wait.until(EC.presence_of_element_located(LOCATORS[key]))

    def _click(self, key: str) -> None:
        self.wait.until(EC.element_to_be_clickable(LOCATORS[key])).click()

    def _fill_text(self, key: str, value: str) -> None:
        element = self._find(key)
        element.clear()
        element.send_keys(value)

    def _esperar_mensagem(self, texto: str) -> None:
        """Espera a nova página exibir a mensagem (evita ler a página anterior)."""
        self.wait.until(EC.text_to_be_present_in_element(LOCATORS["mensagem"], texto))

    def _select(self, key: str, value: str) -> None:
        Select(self._find(key)).select_by_visible_text(value)

    def _entrar(self, nome: str = "Maria Souza", perfil: str = "Editor") -> None:
        self._abrir("entrar")
        self._fill_text("nome", nome)
        self._select("perfil", perfil)
        self._click("btn_entrar")
        self._find("lista_atas")

    def _cadastrar_ata(self, titulo: str, tipo: str = "Ordinária", status: str = "Rascunho") -> None:
        self._abrir("nova")
        self._fill_text("titulo", titulo)
        self._select("tipo", tipo)
        self._fill_text("conteudo", self.fake.sentence())
        self._select("status", status)
        self._click("btn_salvar")
        self._find("mensagem")

    def _linha(self, titulo: str):
        """Linha da listagem que contém a ata com o título informado."""
        return self._find("lista_atas").find_element(
            By.XPATH, f".//tr[td[normalize-space()='{titulo}']]"
        )

    def _botoes_da_linha(self, titulo: str) -> list:
        return [b.text for b in self._linha(titulo).find_elements(By.TAG_NAME, "button")]

    def _arquivar(self, titulo: str) -> None:
        self._abrir("listar")
        self._linha(titulo).find_element(By.XPATH, ".//button[.='Arquivar']").click()
        self._esperar_mensagem("Ata arquivada com sucesso.")

    def _requisicao_direta(self, caminho: str) -> list:
        """Envia um POST ao sistema sem usar as telas. Retorna [código, texto]."""
        return self.driver.execute_async_script(
            """
            const [url, terminar] = arguments;
            const token = document.cookie.split("; ").find(c => c.startsWith("csrftoken=")).split("=")[1];
            fetch(url, {method: "POST", headers: {"X-CSRFToken": token}})
                .then(resposta => resposta.text().then(texto => terminar([resposta.status, texto])));
            """,
            f"{self.live_server_url}{caminho}",
        )

    def _filtrar(self, tipo: str = "Todos", data_inicial: str = "", data_final: str = "", status: str = "Ativas") -> None:
        self._select("filtro_tipo", tipo)
        self._fill_text("filtro_data_inicial", data_inicial)
        self._fill_text("filtro_data_final", data_final)
        self._select("filtro_status", status)
        self._click("btn_filtrar")
