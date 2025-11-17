from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('registrar/', views.registrar_apuesta, name='registrar_apuesta'),
    path('apuestas/', views.listar_apuestas, name='listar_apuestas'),
    path('resultado/', views.registrar_resultado, name='registrar_resultado'),
    path('reporte/pdf/', views.generar_reporte_pdf, name='reporte_pdf'),
    path('login/', views.login_view, name='login'),
path('logout/', views.logout_view, name='logout'),
path('voucher/<int:apuesta_id>/', views.generar_voucher, name="voucher"),


]
