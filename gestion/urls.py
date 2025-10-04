from django.urls import path
from . import views

app_name = 'gestion'

urlpatterns = [
    path('', views.home, name='home'),

    # Eventos CRUD
    path('eventos/', views.EventoListView.as_view(), name='eventos_list'),
    path('eventos/crear/', views.EventoCreateView.as_view(), name='evento_crear'),
    path('eventos/<int:pk>/', views.EventoDetailView.as_view(), name='evento_detalle'),
    path('eventos/<int:pk>/editar/', views.EventoUpdateView.as_view(), name='evento_editar'),
    path('eventos/<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='evento_eliminar'),

    # Inscripciones / registros
    path('eventos/<int:pk>/inscribirse/', views.inscribirse_evento, name='inscribirse_evento'),
    path('registros/', views.RegistroListView.as_view(), name='registros_list'),
    path('registros/<int:pk>/eliminar/', views.RegistroDeleteView.as_view(), name='registro_eliminar'),
]
