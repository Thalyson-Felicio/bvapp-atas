from django.urls import path

from atas import views

urlpatterns = [
    path("entrar/", views.entrar, name="entrar"),
    path("atas/", views.lista, name="lista"),
    path("atas/nova/", views.nova, name="nova"),
    path("atas/auditoria/", views.auditoria, name="auditoria"),
    path("atas/<int:ata_id>/editar/", views.editar, name="editar"),
    path("atas/<int:ata_id>/excluir/", views.excluir, name="excluir"),
    path("atas/<int:ata_id>/arquivar/", views.arquivar, name="arquivar"),
]
