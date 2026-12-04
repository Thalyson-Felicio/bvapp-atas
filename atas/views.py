"""
Views do módulo de Atas (RF-25296).

Autoria:
- Thalyson Felicio de Moura
"""

from datetime import date, datetime

from django.contrib import messages
from django.shortcuts import redirect, render

from atas import repositorio

TIPOS = ["Ordinária", "Extraordinária"]
STATUS = ["Rascunho", "Oficializada"]
PERFIS = ["Editor", "Leitor"]


def entrar(request):
    if request.method == "POST":
        request.session["usuario"] = {
            "nome": request.POST["nome"],
            "perfil": request.POST["perfil"],
        }
        return redirect("lista")
    return render(request, "atas/entrar.html", {"perfis": PERFIS})


def _data(texto):
    """Converte "dd/mm/aaaa" em date; texto vazio ou inválido vira None."""
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        return None


def lista(request):
    if "usuario" not in request.session:
        return redirect("entrar")
    filtro = {
        "tipo": request.GET.get("tipo", ""),
        "data_inicial": request.GET.get("data_inicial", ""),
        "data_final": request.GET.get("data_final", ""),
    }
    atas = repositorio.listar(
        tipo=filtro["tipo"],
        data_inicial=_data(filtro["data_inicial"]),
        data_final=_data(filtro["data_final"]),
    )
    for ata in atas:
        ata["data"] = date.fromisoformat(ata["data_criacao"]).strftime("%d/%m/%Y")
    return render(request, "atas/lista.html", {
        "atas": atas, "filtro": filtro, "tipos": TIPOS, "usuario": request.session["usuario"],
    })


def _dados_do_formulario(request):
    dados = {campo: request.POST.get(campo, "").strip() for campo in ("titulo", "tipo", "conteudo", "status")}
    valido = all(dados.values()) and dados["tipo"] in TIPOS and dados["status"] in STATUS
    return dados, valido


def nova(request):
    if "usuario" not in request.session:
        return redirect("entrar")
    dados = {"titulo": "", "tipo": "", "conteudo": "", "status": "Rascunho"}
    if request.method == "POST":
        dados, valido = _dados_do_formulario(request)
        if valido:
            repositorio.criar(**dados)
            messages.success(request, "Ata salva com sucesso.")
            return redirect("lista")
    return render(request, "atas/form.html", {
        "titulo_pagina": "Nova ata", "ata": dados, "tipos": TIPOS, "status": STATUS,
    })


def editar(request, ata_id):
    if "usuario" not in request.session:
        return redirect("entrar")
    ata = repositorio.buscar(ata_id)
    if request.method == "POST":
        dados, valido = _dados_do_formulario(request)
        if valido:
            repositorio.atualizar(ata_id, **dados)
            messages.success(request, "Ata salva com sucesso.")
            return redirect("lista")
        ata = dados
    return render(request, "atas/form.html", {
        "titulo_pagina": "Editar ata", "ata": ata, "tipos": TIPOS, "status": STATUS,
    })


def excluir(request, ata_id):
    if "usuario" not in request.session:
        return redirect("entrar")
    if request.method == "POST":
        repositorio.excluir(ata_id)
        messages.success(request, "Ata excluída com sucesso.")
    return redirect("lista")
