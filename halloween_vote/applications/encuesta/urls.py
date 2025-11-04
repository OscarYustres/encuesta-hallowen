from django.urls import path, re_path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('', views.ingresar_cedula, name='ingresar_cedula'),
    path('menu-grupos/', views.menu_grupos, name='menu_grupos'),
    path('calificar-grupo/<int:grupo_id>/', views.calificar_grupo, name='calificar_grupo'),
    path('gracias/', views.gracias, name='gracias'),
    path('estado-encuestas/', views.estado_encuestas, name='estado_encuestas'),
    path('resultados/', views.resultados_grupos, name='resultados_grupos'),
    
    # Redirect para la URL con guión bajo
    path('estado_encuesta/', RedirectView.as_view(pattern_name='estado_encuestas', permanent=False)),
    path('votar-disfraz/<int:grupo_id>/', views.votar_disfraz, name='votar_disfraz'),  # ← NUEVA
    path('resultados-disfraces/', views.resultados_disfraces, name='resultados_disfraces'),
    path('seleccionar-resultados/', views.seleccionar_resultados, name='seleccionar_resultados'),
]