"""Dados do usuário disponíveis em todos os templates."""

EDITOR = "Editor"
LEITOR = "Leitor"


def usuario(request):
    usuario = request.session.get("usuario")
    return {
        "usuario": usuario,
        "pode_editar": bool(usuario) and usuario["perfil"] == EDITOR,
    }
