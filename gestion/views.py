from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Evento, RegistroEvento, Usuario
from .forms import EventoForm
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

def home(request):
    proximos = Evento.objects.filter(fecha_inicio__gte=timezone.now()).order_by('fecha_inicio')[:6]
    return render(request, 'gestion/home.html', {'proximos': proximos})

class EventoListView(ListView):
    model = Evento
    template_name = 'gestion/evento_list.html'
    context_object_name = 'eventos'
    paginate_by = 10

class EventoDetailView(DetailView):
    model = Evento
    template_name = 'gestion/evento_detail.html'
    context_object_name = 'evento'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        evento = self.get_object()
        user = self.request.user
        perfil = None
        if user.is_authenticated:
            perfil, _ = Usuario.objects.get_or_create(user=user)
            inscrito = RegistroEvento.objects.filter(evento=evento, usuario=perfil).exists()
        else:
            inscrito = False

        capacidad_llena = False
        if evento.capacidad is not None and evento.inscritos_count >= evento.capacidad:
            capacidad_llena = True

        es_organizador = False
        if user.is_authenticated and evento.organizador is not None:
            es_organizador = (evento.organizador.user_id == user.id)

        ctx.update({
            'inscrito': inscrito,
            'capacidad_llena': capacidad_llena,
            'es_organizador': es_organizador,
        })
        return ctx

class EventoCreateView(LoginRequiredMixin, CreateView):
    model = Evento
    form_class = EventoForm
    template_name = 'gestion/evento_form.html'
    success_url = reverse_lazy('gestion:eventos_list')

    def form_valid(self, form):
        # si no se especifica organizador, asignar el perfil del usuario actual
        if not form.cleaned_data.get('organizador'):
            perfil, _ = Usuario.objects.get_or_create(user=self.request.user)
            form.instance.organizador = perfil
            perfil.organizador = True
            perfil.save()
        messages.success(self.request, "Evento creado correctamente.")
        return super().form_valid(form)

class EsOrganizadorOMiembroStaffMixin(UserPassesTestMixin):
    def test_func(self):
        obj = None
        # si la vista tiene get_object (Update/Delete), usarla
        try:
            obj = self.get_object()
        except Exception:
            obj = None
        user = self.request.user
        if user.is_staff:
            return True
        if obj and obj.organizador:
            return obj.organizador.user_id == user.id
        return False

class EventoUpdateView(LoginRequiredMixin, EsOrganizadorOMiembroStaffMixin, UpdateView):
    model = Evento
    form_class = EventoForm
    template_name = 'gestion/evento_form.html'
    success_url = reverse_lazy('gestion:eventos_list')

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permisos para editar este evento.")
        return redirect('gestion:evento_detalle', pk=self.get_object().pk)

class EventoDeleteView(LoginRequiredMixin, EsOrganizadorOMiembroStaffMixin, DeleteView):
    model = Evento
    template_name = 'gestion/evento_confirm_delete.html'
    success_url = reverse_lazy('gestion:eventos_list')

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permisos para eliminar este evento.")
        return redirect('gestion:evento_detalle', pk=self.get_object().pk)

@login_required
def inscribirse_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    perfil, _ = Usuario.objects.get_or_create(user=request.user)

    if RegistroEvento.objects.filter(evento=evento, usuario=perfil).exists():
        messages.warning(request, "Ya estás inscrito en este evento.")
        return redirect('gestion:evento_detalle', pk=pk)

    if evento.capacidad is not None and evento.inscritos_count >= evento.capacidad:
        messages.error(request, "El evento está completo.")
        return redirect('gestion:evento_detalle', pk=pk)

    RegistroEvento.objects.create(evento=evento, usuario=perfil)
    messages.success(request, "Inscripción realizada con éxito.")
    return redirect('gestion:evento_detalle', pk=pk)

class RegistroListView(LoginRequiredMixin, ListView):
    model = RegistroEvento
    template_name = 'gestion/registro_list.html'
    context_object_name = 'registros'
    paginate_by = 20

    def get_queryset(self):
        perfil, _ = Usuario.objects.get_or_create(user=self.request.user)
        return RegistroEvento.objects.filter(usuario=perfil)

class RegistroDeleteView(LoginRequiredMixin, DeleteView):
    model = RegistroEvento
    template_name = 'gestion/registro_confirm_delete.html'
    success_url = reverse_lazy('gestion:registros_list')

    def get_queryset(self):
        # permitir eliminar si el que solicita es el propio usuario o staff
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        perfil, _ = Usuario.objects.get_or_create(user=self.request.user)
        return qs.filter(usuario=perfil)
