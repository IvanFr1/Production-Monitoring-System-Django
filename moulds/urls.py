from django.urls import path

from . import views

app_name = "moulds"

urlpatterns = [
    path("", views.mould_list, name="list"),
    path("<int:pk>/", views.mould_detail, name="detail"),
]
