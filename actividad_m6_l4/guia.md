# Guía paso a paso — Actividad M6 L4: Formularios en Django

## Requisitos previos

Asegúrate de tener Python 3 instalado. Todo se ejecuta desde la terminal en la raíz del proyecto (`/workspaces/django-practico4`).

---

## Paso 1 — Crear y activar un entorno virtual

```bash
python -m venv venv
```

Esto crea una carpeta `venv/` con una copia aislada de Python.

### Activar el entorno

- **Linux / Mac:**
  ```bash
  source venv/bin/activate
  ```
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```

Al activarlo, verás `(venv)` al inicio de la línea de comandos.

### Desactivar (cuando termines)

```bash
deactivate
```

---

## Paso 2 — Instalar Django

```bash
pip install django
```

Verifica que se instaló correctamente:

```bash
django-admin --version
```

### Congelar dependencias (opcional pero recomendado)

```bash
pip freeze > requirements.txt
```

Esto guarda la lista de paquetes instalados para que otro desarrollador pueda replicar el entorno con `pip install -r requirements.txt`.

---

## Paso 3 — Crear el proyecto Django

```bash
django-admin startproject config .
```

- El `.` al final hace que los archivos se creen en el directorio actual y no dentro de una subcarpeta.
- Esto genera `manage.py`, `config/settings.py`, `config/urls.py`, etc.

---

## Paso 4 — Crear la aplicación

```bash
python manage.py startapp miapp
```

Reemplaza `miapp` por el nombre que quieras (ej: `contacto`, `core`, `paginas`).

Esto crea una carpeta `miapp/` con `models.py`, `views.py`, etc.

---

## Paso 5 — Registrar la app en settings.py

Abre `config/settings.py` y agrega tu app a `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    # ... otros ...
    'miapp',  # <-- agrega esta línea
]
```

---

## Paso 6 — Configurar templates y crear base.html

### 6.1 Revisa la configuración de templates

En `config/settings.py` busca la variable `TEMPLATES`. Debe verse así por defecto:

```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        # ...
    },
]
```

Con `APP_DIRS: True`, Django ya busca templates dentro de cada app en una carpeta llamada `templates/`.

### 6.2 Crear la carpeta global de templates

```bash
mkdir templates
```

Luego en `settings.py`, modifica `DIRS`:

```python
'DIRS': [BASE_DIR / 'templates'],
```

### 6.3 Crear `templates/base.html`

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Mi Proyecto{% endblock %}</title>
</head>
<body>
    <header>
        <h1>Mi Proyecto Django</h1>
        <nav>
            <a href="{% url 'contacto' %}">Contacto</a>
        </nav>
        <hr>
    </header>

    <main>
        {% block content %}
        {% endblock %}
    </main>

    <footer>
        <hr>
        <p>&copy; 2026 - Mi Proyecto</p>
    </footer>
</body>
</html>
```

Puntos clave:
- `{% block content %}` y `{% block title %}` son los ganchos que las plantillas hijas llenarán.
- `{% url 'contacto' %}` genera la URL automáticamente según el nombre que definas en `urls.py`.

---

## Paso 7 — Crear el formulario con `forms.py`

Dentro de tu app (`miapp/`), crea el archivo `forms.py`:

```python
from django import forms


class ContactoForm(forms.Form):
    nombre = forms.CharField(
        label='Nombre',
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Tu nombre'})
    )
    correo = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'placeholder': 'tu@correo.com'})
    )
    mensaje = forms.CharField(
        label='Mensaje',
        widget=forms.Textarea(attrs={'placeholder': 'Escribe tu mensaje aquí...'}),
        min_length=10,
    )
```

`min_length=10` hace que Django rechace automáticamente mensajes con menos de 10 caracteres y muestre el error correspondiente.

### Alternativa con validación manual (más explícita)

```python
from django import forms
from django.core.exceptions import ValidationError


class ContactoForm(forms.Form):
    nombre = forms.CharField(label='Nombre', max_length=100)
    correo = forms.EmailField(label='Correo electrónico')
    mensaje = forms.CharField(label='Mensaje', widget=forms.Textarea)

    def clean_mensaje(self):
        mensaje = self.cleaned_data.get('mensaje')
        if len(mensaje) < 10:
            raise ValidationError('El mensaje debe tener al menos 10 caracteres.')
        return mensaje
```

---

## Paso 8 — Crear la vista

En `miapp/views.py`:

```python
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
```

### Explicación del patrón

| Método | Acción |
|--------|--------|
| `GET`  | Se crea un `ContactoForm()` vacío y se renderiza. |
| `POST` | Se crea un `ContactoForm(request.POST)` con los datos enviados. Si `is_valid()` es `True`, se procesa y se muestra éxito. Si no, el formulario vuelve con los errores. |

---

## Paso 9 — Crear el template `contacto.html`

En `templates/contacto.html`:

```html
{% extends "base.html" %}

{% block title %}Contacto{% endblock %}

{% block content %}
    <h2>Formulario de Contacto</h2>

    {% if exito %}
        <p style="color: green;">¡Mensaje enviado correctamente!</p>
    {% endif %}

    <form method="post">
        {% csrf_token %}

        {% for field in formulario %}
            <div>
                {{ field.label_tag }}
                {{ field }}
                {% if field.errors %}
                    <ul style="color: red;">
                        {% for error in field.errors %}
                            <li>{{ error }}</li>
                        {% endfor %}
                    </ul>
                {% endif %}
            </div>
            <br>
        {% endfor %}

        <button type="submit">Enviar</button>
    </form>
{% endblock %}
```

> **Nota sobre CSRF**: `{% csrf_token %}` es obligatorio en todo formulario Django por seguridad. Sin esto, Django rechazará el envío con error 403.

---

## Paso 10 — Configurar las URLs

### 10.1 En la app

Crea `miapp/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path('contacto/', views.contacto, name='contacto'),
]
```

### 10.2 En el proyecto

Modifica `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('miapp.urls')),
]
```

---

## Paso 11 — Probar el proyecto

### 11.1 Migraciones (por si acaso)

```bash
python manage.py migrate
```

### 11.2 Ejecutar el servidor

```bash
python manage.py runserver
```

Abre el navegador en `http://127.0.0.1:8000/contacto/`.

### 11.3 Pruebas que deberías hacer

1. Cargar la página → formulario vacío con header/footer de `base.html`.
2. Enviar vacío → errores en todos los campos.
3. Escribir mensaje de 5 caracteres → error de validación (mínimo 10).
4. Llenar todo correctamente → mensaje de éxito verde.

---

## Resumen del flujo

```
Navegador                     Django
   |                            |
   |--- GET /contacto/ -------->|
   |                            |--> ContactoForm() vacío
   |                            |--> render(contacto.html)
   |<--- HTML con formulario ---|
   |                            |
   |--- POST /contacto/ ------->|
   |   (nombre, correo, msj)    |--> ContactoForm(request.POST)
   |                            |--> is_valid()?
   |                            |   ├── Sí → exito=True
   |                            |   └── No → form con errores
   |                            |--> render(contacto.html)
   |<--- HTML con resultados ---|
```

## Recordatorio

Al cerrar la terminal, el entorno virtual se desactiva. La próxima vez que retomes el proyecto:

```bash
source venv/bin/activate   # reactivar el entorno
python manage.py runserver # arrancar el servidor
```
