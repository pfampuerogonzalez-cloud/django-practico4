from django.shortcuts import render

# Create your views here.

from django.shortcuts import render
from .forms import ContactoForm


def contacto(request):
    if request.method == 'POST':
        formulario = ContactoForm(request.POST)
        if formulario.is_valid():
            # Aquí procesarías los datos (guardar, enviar email, etc.)
            contexto = {'formulario': ContactoForm(), 'exito': True}
        else:
            contexto = {'formulario': formulario}
    else:
        contexto = {'formulario': ContactoForm()}

    return render(request, 'contacto.html', contexto)