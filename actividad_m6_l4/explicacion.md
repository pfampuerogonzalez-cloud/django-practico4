# Explicación detallada — Formularios en Django (M6 L4)

## Índice

1. [Estructura del proyecto](#1-estructura-del-proyecto)
2. [Entorno virtual](#2-entorno-virtual)
3. [Flujo de una petición en Django](#3-flujo-de-una-petición-en-django)
4. [Archivo forms.py — Formularios con clases](#4-archivo-formspy)
5. [Archivo views.py — La lógica del controlador](#5-archivo-viewspy)
6. [URLs — El enrutador](#6-urls)
7. [Templates — La capa de presentación](#7-templates)
8. [Formularios a detalle](#8-formularios-a-detalle)
9. [Tags de Django Template Language (DTL)](#9-tags-de-django-template-language)
10. [Glosario de importaciones](#10-glosario-de-importaciones)

---

## 1. Estructura del proyecto

```
django-practico4/
├── venv/                  # Entorno virtual (no tocar)
├── templates/             # Templates globales
│   ├── base.html          # Plantilla base
│   └── contacto.html      # Template del formulario
├── config/                # Proyecto Django (configuración)
│   ├── __init__.py
│   ├── settings.py        # Configuración general
│   ├── urls.py            # URLs raíz del proyecto
│   └── wsgi.py            # Servidor WSGI (producción)
├── miapp/                 # Aplicación Django
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py           # Formulario ContactoForm
│   ├── models.py
│   ├── urls.py            # URLs de la app
│   ├── views.py           # Vista contacto
│   └── tests.py
├── manage.py              # Punto de entrada (CLI de Django)
└── requirements.txt       # Dependencias del proyecto
```

### ¿Qué es un "proyecto" vs una "app"?

| Concepto | Qué es |
|----------|--------|
| **Proyecto** (`config/`) | Es el sitio web completo. Contiene la configuración global. |
| **App** (`miapp/`) | Es un módulo dentro del proyecto que hace una cosa específica (ej: contacto, blog, usuarios). |

---

## 2. Entorno virtual

### ¿Qué es?

Un entorno virtual es una copia aislada de Python con sus propias librerías. Sirve para:

- No contaminar el Python del sistema.
- Cada proyecto tiene sus propias dependencias sin conflictos.
- Facilita reproducir el proyecto en otra máquina.

### Comandos clave

```bash
python -m venv venv          # Crear el entorno
source venv/bin/activate     # Activarlo (Linux/Mac)
venv\Scripts\activate        # Activarlo (Windows)
pip install django           # Instalar dentro del entorno
pip freeze > requirements.txt # Guardar las dependencias
deactivate                   # Salir del entorno
```

### ¿Qué pasa si no activas el entorno?

Si ejecutas `python manage.py runserver` sin activar el entorno, obtendrás un error del tipo `ModuleNotFoundError: No module named 'django'` porque Django está instalado dentro de `venv/`, no en el sistema.

---

## 3. Flujo de una petición en Django

Cuando un usuario visita `http://127.0.0.1:8000/contacto/`, ocurre lo siguiente:

```
  Navegador
      │
      │  GET /contacto/
      ▼
┌─────────────────────┐
│   config/urls.py    │  ← Recibe la petición
│                     │
│   path('', include( │
│       'miapp.urls') │  ← Delega a miapp/urls.py
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   miapp/urls.py     │  ← Busca la ruta /contacto/
│                     │
│   path('contacto/', │
│       views.contacto│  ← Asigna la vista contacto
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   miapp/views.py    │  ← Ejecuta la función contacto()
│                     │
│   def contacto(     │
│       request):     │
│                     │
│   ¿GET o POST?      │
│     ├─ GET  → form vacío
│     └─ POST → form con datos
│                     │
│   render(request,   │
│       'contacto.html│
│       {formulario}) │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ contacto.html       │  ← Django procesa el template
│                     │
│  {% extends "       │
│      base.html" %}  │  ← Se inyecta en base.html
│                     │
│  {% for field in    │
│      formulario %}  │  ← Itera los campos
│  {{ field }}        │  ← Renderiza cada campo
└─────────┬───────────┘
          │
          ▼
   HTML completo enviado al navegador
```

### ¿Qué es `request`?

`request` es un objeto que contiene TODO sobre la petición del usuario:

```python
request.method      # 'GET' o 'POST'
request.POST        # Diccionario con datos enviados en POST
request.GET         # Datos en la URL (query string)
request.user        # Usuario autenticado (o AnonymousUser)
request.path        # Ruta solicitada, ej: '/contacto/'
```

---

## 4. Archivo forms.py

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

### Explicación línea por línea

| Línea | Explicación |
|-------|-------------|
| `from django import forms` | Importa el módulo de formularios de Django. Sin esto no puedes crear formularios. |
| `class ContactoForm(forms.Form):` | Define una clase que hereda de `forms.Form`. Esto la convierte en un formulario Django. |
| `nombre = forms.CharField(...)` | Campo de texto. `CharField` = cualquier texto. |
| `label='Nombre'` | Texto visible que acompaña al campo en el HTML. |
| `max_length=100` | Validación: el texto no puede exceder 100 caracteres. |
| `widget=forms.TextInput(...)` | Widget = cómo se renderiza el campo en HTML. `TextInput` = `<input type="text">`. |
| `attrs={'placeholder': ...}` | Atributos HTML adicionales. `placeholder` = texto de ayuda dentro del input. |
| `forms.EmailField` | Similar a CharField pero valida que el texto tenga formato de email (con @ y dominio). |
| `forms.Textarea` | Widget que renderiza un `<textarea>` (para textos largos). |
| `min_length=10` | Validación: el texto debe tener al menos 10 caracteres. |

### forms.Form vs forms.ModelForm

| `forms.Form` | `forms.ModelForm` |
|---|---|
| Formulario independiente, no ligado a la BD. | Se genera automáticamente desde un modelo de BD. |
| Debes definir cada campo manualmente. | Los campos se infieren del modelo. |
| Útil para formularios de contacto, búsqueda, etc. | Útil para CRUD de modelos. |

### Widgets comunes

```python
forms.TextInput         # <input type="text">
forms.EmailInput        # <input type="email">
forms.PasswordInput     # <input type="password">
forms.Textarea          # <textarea>
forms.Select            # <select>
forms.CheckboxInput     # <input type="checkbox">
forms.RadioSelect       # <input type="radio">
forms.DateInput         # <input type="date">
forms.FileInput         # <input type="file">
```

### ¿Qué es `attrs`?

`attrs` es un diccionario que se traduce directamente a atributos HTML del tag:

```python
forms.TextInput(attrs={'class': 'mi-clase', 'id': 'nombre-id', 'placeholder': 'Escribe...'})
# Genera: <input type="text" class="mi-clase" id="nombre-id" placeholder="Escribe...">
```

### ¿Cómo funciona la validación con `min_length`?

Cuando llamas a `formulario.is_valid()`, Django recorre cada campo y ejecuta sus validadores. `min_length=10` agrega un validador interno que verifica `len(valor) >= 10`. Si falla, genera un mensaje de error automático (ej: "Asegúrese de que este valor tenga al menos 10 caracteres").

---

## 5. Archivo views.py

```python
from django.shortcuts import render
from .forms import ContactoForm


def contacto(request):
    if request.method == 'POST':
        formulario = ContactoForm(request.POST)
        if formulario.is_valid():
            contexto = {'formulario': ContactoForm(), 'exito': True}
        else:
            contexto = {'formulario': formulario}
    else:
        contexto = {'formulario': ContactoForm()}

    return render(request, 'contacto.html', contexto)
```

### Explicación línea por línea

| Línea | Explicación |
|-------|-------------|
| `from django.shortcuts import render` | Importa la función `render`, que combina un template con un diccionario de contexto y devuelve un `HttpResponse`. |
| `from .forms import ContactoForm` | Importa el formulario que definiste en `forms.py`. El `.` significa "desde el mismo directorio". |
| `def contacto(request):` | Define una función vista. El nombre es arbitrario. `request` es obligatorio como primer parámetro. |
| `if request.method == 'POST':` | Pregunta si el usuario envió el formulario (vs. simplemente cargar la página). |
| `ContactoForm(request.POST)` | Crea el formulario **con datos**. `request.POST` es un diccionario con los datos que el usuario escribió. |
| `formulario.is_valid()` | Ejecuta TODAS las validaciones del formulario. Devuelve `True` o `False`. |
| `formulario.cleaned_data` | Si `is_valid()` es `True`, aquí están los datos **limpios y validados**. |
| `{'formulario': ContactoForm(), 'exito': True}` | Crea un formulario vacío (para reiniciar) y pasa una bandera de éxito. |
| `{'formulario': formulario}` | Pasa el formulario CON LOS ERRORES incluidos para que el template los muestre. |
| `return render(...)` | Combina el template con el contexto y devuelve la respuesta HTTP. |

### ¿Qué pasa dentro de `is_valid()`?

```
is_valid()
    │
    ├── 1. Ejecuta validadores del campo (min_length, max_length, etc.)
    ├── 2. Ejecuta métodos clean_<campo>() si existen
    ├── 3. Ejecuta clean() del formulario (validación cruzada)
    │
    ├── Si todo ok → cleaned_data se llena, devuelve True
    └── Si hay errores → errors se llena, devuelve False
```

### ¿Qué contiene `cleaned_data`?

Es un diccionario con los datos validados y convertidos al tipo Python correcto:

```python
formulario.cleaned_data['nombre']   # → str ej: "Juan"
formulario.cleaned_data['correo']   # → str ej: "juan@correo.com"
formulario.cleaned_data['mensaje']  # → str ej: "Hola, quería consultar..."
```

Siempre debes usar `cleaned_data` en lugar de `request.POST` directamente porque:
1. Los datos ya están validados.
2. Los datos están convertidos al tipo correcto.
3. `request.POST` siempre son strings; `cleaned_data` puede ser int, date, etc.

---

## 6. URLs

### miapp/urls.py

```python
from django.urls import path
from . import views

urlpatterns = [
    path('contacto/', views.contacto, name='contacto'),
]
```

### config/urls.py

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('miapp.urls')),
]
```

### Explicación

| Elemento | Explicación |
|----------|-------------|
| `path('contacto/', ...)` | Primer argumento: el patrón de URL (lo que va después del dominio). |
| `views.contacto` | Segundo argumento: la función vista a ejecutar (sin paréntesis). |
| `name='contacto'` | Nombre único para esta URL. Se usa en templates con `{% url 'contacto' %}`. |
| `include('miapp.urls')` | Incluye todas las URLs de la app. Así el proyecto principal queda limpio. |
| `path('', ...)` | Cadena vacía = raíz del sitio. |

### ¿Por qué separar urls.py?

- **Organización**: Cada app tiene sus propias URLs.
- **Reutilización**: Puedes mover una app a otro proyecto y sus URLs viajan con ella.
- **Mantenibilidad**: No tienes un `urls.py` gigante con cien rutas.

### El parámetro `name` y las URLs inversas

```python
path('contacto/', views.contacto, name='contacto')
```

En el template:
```html
<a href="{% url 'contacto' %}">Contacto</a>
<!-- Genera: <a href="/contacto/">Contacto</a> -->
```

Ventaja: si cambias la URL de `'contacto/'` a `'contactanos/'`, todos los templates se actualizan automáticamente porque usan el `name`, no la ruta硬codeada.

---

## 7. Templates

### base.html

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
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

### contacto.html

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

### ¿Cómo funciona `{% extends %}`?

Cuando Django encuentra `{% extends "base.html" %}`:

1. Carga `base.html` completo.
2. Busca los bloques `{% block %}` en `contacto.html`.
3. Reemplaza el contenido de cada bloque en `base.html` con el de `contacto.html`.
4. Todo lo que esté fuera de `{% block %}` en `contacto.html` **se ignora**.

```
base.html                          contacto.html                Resultado final
┌──────────────────┐               ┌──────────────────┐        ┌──────────────────┐
│ <html>           │               │ {% extends       │        │ <html>           │
│   <head>         │               │   "base.html" %} │        │   <head>         │
│     <title>      │  ◄── BLOCK ── │ {% block title %}│  ──►   │     <title>      │
│       block title│               │   Contacto       │        │       Contacto   │
│     </title>     │               │ {% endblock %}   │        │     </title>     │
│   </head>        │               └──────────────────┘        │   </head>        │
│   <body>         │                                           │   <body>         │
│     <header>...  │                                           │     <header>...  │
│     <main>       │  ◄── BLOCK ── ┌──────────────────┐        │     <main>       │
│       block      │               │ {% block content %}│────► │       <form>...  │
│       content    │               │   <form>...      │        │     </main>      │
│     </main>      │               │ {% endblock %}   │        │     <footer>...  │
│     <footer>...  │               └──────────────────┘        │   </body>        │
│   </body>        │                                           │ </html>          │
│ </html>          │                                           └──────────────────┘
└──────────────────┘
```

### Renderizado manual de campos vs `form.as_p`

La guía usa renderizado manual:

```html
{% for field in formulario %}
    <div>
        {{ field.label_tag }}   <!-- <label for="id_nombre">Nombre:</label> -->
        {{ field }}             <!-- <input type="text" name="nombre" ...> -->
        {% if field.errors %}   <!-- Si hay errores en este campo -->
            <ul>
                {% for error in field.errors %}
                    <li>{{ error }}</li>  <!-- "Este campo es obligatorio" -->
                {% endfor %}
            </ul>
        {% endif %}
    </div>
{% endfor %}
```

Esto te da control total. `form.as_p` haría lo mismo automáticamente pero con menos control del HTML.

### ¿Qué es `{% csrf_token %}`?

CSRF (Cross-Site Request Forgery) es un ataque donde un sitio malicioso engaña al usuario para enviar datos a tu sitio sin su consentimiento.

`{% csrf_token %}` genera un token único que Django verifica en cada `POST`. Si el token no coincide, Django rechaza la petición con error 403.

```
<form method="post">
    {% csrf_token %}   <!-- Genera: <input type="hidden" name="csrfmiddlewaretoken" value="abc123..."> -->
    ...
</form>
```

**Siempre debe ir dentro del `<form>` en todo formulario que use `method="post"`**.

---

## 8. Formularios a detalle

### Ciclo de vida de un formulario

```
           ┌──────────────────┐
           │  Usuario carga   │
           │  la página (GET) │
           └────────┬─────────┘
                    │
                    ▼
           ┌──────────────────┐
           │  Formulario vacío │
           │  se renderiza     │
           └────────┬─────────┘
                    │
           ┌──────────────────┐
           │  Usuario llena   │
           │  y envía (POST)  │
           └────────┬─────────┘
                    │
                    ▼
           ┌──────────────────┐
           │  is_valid()      │
           │  ┌─ True  ──────►│──► Procesar datos
           │  └─ False ──────►│──► Formulario con errores
           └──────────────────┘
```

### ¿Qué contiene `formulario.errors`?

Es un diccionario donde las llaves son los nombres de campo y los valores son listas de mensajes de error:

```python
formulario.errors
# {
#     'nombre': ['Este campo es obligatorio.'],
#     'correo': ['Introduzca una dirección de correo electrónico válida.'],
#     'mensaje': ['Asegúrese de que este valor tenga al menos 10 caracteres.']
# }
```

### Atributos y métodos clave del formulario

```python
formulario = ContactoForm()

formulario.is_bound        # True si se creó con datos (request.POST)
formulario.is_valid()      # Ejecuta validación, True/False
formulario.cleaned_data    # Datos validados (solo si is_valid() es True)
formulario.errors          # Diccionario de errores
formulario.fields          # Diccionario de campos del formulario
formulario['nombre']       # Acceder a un campo específico
formulario.as_p()          # Renderiza como <p>
formulario.as_table()      # Renderiza como <table>
formulario.as_ul()         # Renderiza como <ul>
```

---

## 9. Tags de Django Template Language

| Tag | Función | Ejemplo |
|-----|---------|---------|
| `{% extends %}` | Hereda de otra plantilla | `{% extends "base.html" %}` |
| `{% block %}` | Define contenido reemplazable | `{% block content %}...{% endblock %}` |
| `{% endblock %}` | Cierra un bloque | `{% endblock %}` |
| `{% if %}` | Condicional | `{% if exito %}...{% endif %}` |
| `{% endif %}` | Cierra un if | `{% endif %}` |
| `{% for %}` | Itera sobre una lista | `{% for field in formulario %}...{% endfor %}` |
| `{% endfor %}` | Cierra un for | `{% endfor %}` |
| `{% csrf_token %}` | Genera token CSRF | `{% csrf_token %}` |
| `{% url %}` | Genera URL a partir del name | `{% url 'contacto' %}` |

### Variables (expresiones entre `{{ }}`)

```django
{{ formulario }}          # Renderiza el formulario completo
{{ field }}               # Renderiza un campo individual
{{ field.label_tag }}     # Renderiza la etiqueta <label>
{{ field.errors }}        # Renderiza los errores del campo
{{ error }}               # Un mensaje de error individual
{{ exito }}               # Variable booleana (True/False)
```

### Filtros (modifican variables con `|`)

```django
{{ valor|default:"nada" }}   # Si valor es vacío, muestra "nada"
{{ texto|upper }}            # Convierte a mayúsculas
{{ texto|lower }}            # Convierte a minúsculas
{{ texto|length }}           # Longitud del texto
{{ numero|date:"d/m/Y" }}    # Formatear fecha
```

---

## 10. Glosario de importaciones

### En `forms.py`

```python
from django import forms
```
| Clase | Qué es |
|-------|--------|
| `forms.Form` | Clase base para formularios personalizados. |
| `forms.CharField` | Campo de texto. |
| `forms.EmailField` | Campo que valida formato email. |
| `forms.TextInput` | Widget → `<input type="text">`. |
| `forms.EmailInput` | Widget → `<input type="email">`. |
| `forms.Textarea` | Widget → `<textarea>`. |

### En `views.py`

```python
from django.shortcuts import render
```
| Función | Qué hace |
|---------|----------|
| `render(request, template, contexto)` | Junta un template con datos y devuelve una respuesta HTTP. |

```python
from .forms import ContactoForm
```
El `.` significa "en el mismo directorio que este archivo". Importa la clase `ContactoForm` desde `forms.py` de la misma app.

### En `urls.py`

```python
from django.urls import path, include
```
| Función | Qué hace |
|---------|----------|
| `path(ruta, vista, name)` | Asigna una URL a una vista. |
| `include(modulo_urls)` | Incluye URLs de otra app. |

---

## Resumen visual del flujo completo

```
                          PETICIÓN HTTP
                              │
                              ▼
                     ┌────────────────┐
                     │  WSGI (server) │
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  config/urls   │  ← Enrutamiento raíz
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  miapp/urls    │  ← Enrutamiento de app
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  views.py      │  ← Lógica de negocio
                     │                │
                     │  request.method│
                     │  ├─ GET  → Form vacío
                     │  └─ POST → Form con datos
                     │       └─ is_valid()
                     │           ├─ True  → éxito
                     │           └─ False → errores
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  contacto.html │  ← Template
                     │                │
                     │  {% extends %} │  ← base.html
                     │  {% for field %}│  ← Itera campos
                     │  {{ field }}   │  ← Renderiza input
                     │  {{ errors }}  │  ← Muestra errores
                     └───────┬────────┘
                             │
                             ▼
                     RESPUESTA HTML
```
