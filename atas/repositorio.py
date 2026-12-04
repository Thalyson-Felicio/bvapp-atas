"""
Leitura e gravação das Atas em um arquivo JSON (sem banco de dados).

Autoria:
- Thalyson Felicio de Moura
"""

import json
from datetime import date

from django.conf import settings
from django.utils import timezone

RASCUNHO = "Rascunho"
OFICIALIZADA = "Oficializada"
ARQUIVADA = "Arquivada"


def _ler():
    arquivo = settings.ATAS_ARQUIVO
    if not arquivo.exists():
        return {"atas": [], "auditoria": []}
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    dados.setdefault("auditoria", [])
    return dados


def _gravar(dados):
    arquivo = settings.ATAS_ARQUIVO
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def listar(tipo=None, data_inicial=None, data_final=None, status=None):
    atas = _ler()["atas"]
    if status:
        atas = [a for a in atas if a["status"] == status]
    else:
        # Listagem padrão: Atas arquivadas não aparecem (RN03).
        atas = [a for a in atas if a["status"] != ARQUIVADA]
    if tipo:
        atas = [a for a in atas if a["tipo"] == tipo]
    if data_inicial:
        atas = [a for a in atas if data_criacao(a) >= data_inicial]
    if data_final:
        atas = [a for a in atas if data_criacao(a) <= data_final]
    return atas


def data_criacao(ata):
    return date.fromisoformat(ata["data_criacao"])


def _encontrar(dados, ata_id):
    for ata in dados["atas"]:
        if ata["id"] == ata_id:
            return ata
    return None


def buscar(ata_id):
    return _encontrar(_ler(), ata_id)


def criar(titulo, tipo, conteudo, status):
    dados = _ler()
    novo_id = max([a["id"] for a in dados["atas"]], default=0) + 1
    ata = {
        "id": novo_id,
        "titulo": titulo,
        "tipo": tipo,
        "conteudo": conteudo,
        "status": status,
        "data_criacao": date.today().isoformat(),
    }
    dados["atas"].append(ata)
    _gravar(dados)
    return ata


def atualizar(ata_id, titulo, tipo, conteudo, status):
    dados = _ler()
    ata = _encontrar(dados, ata_id)
    if ata:
        ata.update(titulo=titulo, tipo=tipo, conteudo=conteudo, status=status)
        _gravar(dados)


def arquivar(ata_id):
    """Arquiva a Ata oficializada, alterando somente o status (RN02)."""
    dados = _ler()
    ata = _encontrar(dados, ata_id)
    if not ata or ata["status"] != OFICIALIZADA:
        return False
    ata["status"] = ARQUIVADA
    _gravar(dados)
    return True


def excluir(ata_id):
    """Exclui somente a Ata em rascunho; oficializada ou arquivada não (RN05, RN06)."""
    dados = _ler()
    restantes = [a for a in dados["atas"] if not (a["id"] == ata_id and a["status"] == RASCUNHO)]
    if len(restantes) == len(dados["atas"]):
        return False
    dados["atas"] = restantes
    _gravar(dados)
    return True


def registrar_auditoria(usuario, acao, ata):
    """Registra uma ação na auditoria (RN07, RF-25310)."""
    dados = _ler()
    dados["auditoria"].append({
        "usuario": usuario,
        "data_hora": timezone.localtime().strftime("%d/%m/%Y %H:%M:%S"),
        "acao": acao,
        "ata": ata,
    })
    _gravar(dados)


def listar_auditoria():
    return _ler()["auditoria"]
