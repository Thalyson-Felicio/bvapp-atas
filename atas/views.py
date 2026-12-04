"""
Views do módulo de Atas (RF-25296).

Autoria:
- Thalyson Felicio de Moura
"""

from datetime import datetime
from functools import wraps

from django.contrib import messages
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from atas import repositorio
from atas.context_processors import EDITOR, LEITOR

TIPOS = ["Ordinária", "Extraordinária"]
STATUS = [repositorio.RASCUNHO, repositorio.OFICIALIZADA]
PERFIS = [EDITOR, LEITOR]


def exige_usuario(view):
    """Redireciona para a página de entrada quando ninguém entrou no sistema."""
    @wraps(view)
    def verificar(request, *args, **kwargs):
        if "usuario" not in request.session:
            return redirect("entrar")
        return view(request, *args, **kwargs)
    return verificar


def exige_editor(mensagem):
    """Recusa a ação (código 403) quando o perfil não é "Editor" (RN01)."""
    def decorador(view):
        @wraps(view)
        def verificar(request, *args, **kwargs):
            if request.session["usuario"]["perfil"] != EDITOR:
                return HttpResponseForbidden(mensagem)
            return view(request, *args, **kwargs)
        return verificar
    return decorador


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


@exige_usuario
def lista(request):
    filtro = {
        "tipo": request.GET.get("tipo", ""),
        "data_inicial": request.GET.get("data_inicial", ""),
        "data_final": request.GET.get("data_final", ""),
        "status": request.GET.get("status", ""),
    }
    atas = repositorio.listar(
        tipo=filtro["tipo"],
        data_inicial=_data(filtro["data_inicial"]),
        data_final=_data(filtro["data_final"]),
        status=filtro["status"],
    )
    for ata in atas:
        ata["data"] = repositorio.data_criacao(ata).strftime("%d/%m/%Y")
    return render(request, "atas/lista.html", {
        "atas": atas, "filtro": filtro, "tipos": TIPOS,
    })


def _dados_do_formulario(request):
    dados = {campo: request.POST.get(campo, "").strip() for campo in ("titulo", "tipo", "conteudo", "status")}
    valido = all(dados.values()) and dados["tipo"] in TIPOS and dados["status"] in STATUS
    return dados, valido


@exige_usuario
@exige_editor("Você não tem permissão para editar atas.")
def nova(request):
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


@exige_usuario
@exige_editor("Você não tem permissão para editar atas.")
def editar(request, ata_id):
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


@exige_usuario
@exige_editor("Você não tem permissão para excluir atas.")
def excluir(request, ata_id):
    if request.method == "POST":
        if not repositorio.excluir(ata_id):
            return HttpResponseForbidden("Atas oficializadas não podem ser excluídas.")
        messages.success(request, "Ata excluída com sucesso.")
    return redirect("lista")


@exige_usuario
@exige_editor("Você não tem permissão para arquivar atas.")
def arquivar(request, ata_id):
    if request.method == "POST" and repositorio.arquivar(ata_id):
        ata = repositorio.buscar(ata_id)
        repositorio.registrar_auditoria(request.session["usuario"]["nome"], "Arquivamento", ata["titulo"])
        messages.success(request, "Ata arquivada com sucesso.")
    return redirect("lista")


@exige_usuario
def auditoria(request):
    return render(request, "atas/auditoria.html", {"registros": repositorio.listar_auditoria()})
