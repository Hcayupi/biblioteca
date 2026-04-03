from django.db import IntegrityError,transaction, models
from django.http import Http404, JsonResponse
from django.contrib.auth import login, logout
from django.contrib import messages
from django.shortcuts import get_object_or_404, render, redirect
from django.db.models import Count
from biblioteca_app.forms.book_form import BookForm
from .forms.author_forms import AuthorForm
from .forms.login_form import LoginForm
from .forms.register_user_form import RegisterForm
from .forms.publisher_forms import PublisherForm
from .models import (Author,Publisher, Book)
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST,require_http_methods


def login_view(request):
    if request.user.is_authenticated:
        return redirect("authors")
    
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()
            login(request, user)

            return redirect("authors")
        else:
            messages.error(request, "Usuario o contraseña incorrectos.")
    else:
        form =LoginForm(request)

    return render(request, "login/login.html", {"login_form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


def register_view(request):

    if request.user.is_authenticated:
        return redirect("authors")
    
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(request, "Usuario creado correctamente")
            return redirect("authors")
    else:
        form = RegisterForm()

    return render(request, "register/register.html", {"register_form":form})

@login_required
def authors_page(request):
    autores = Author.objects.all()
    context= {
        "autores": autores
    }
    return render(request, "author/page.html", context)


def authors_api(request):
    autores = list(Author.objects.values())
    return JsonResponse(autores, safe=False)

@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"]) 
def books_list(request):

    '''
        Recuperar información de la base de datos
        Ejemplos:

        1.- libros = Book.objects.all()
        2.- libros = Book.objects.value('id', 'name')
        3.- libros = Book.objects.get(name="nombre_libro") --> puede ser cualquier campo como id u otro
        4.- libros = Book.objects.filter(title__icontains="Harry") --> Libros que el título contenga "Harry"
        5.- libros = Book.objects.filter(title__startswith="hola") --> libros que el título comience con "hola"
        6.- Limitación QuerySet:  
                                - Book.objects.all()[:5]  --> esto devuelve los primeros 5 objetos
                                - Book.objects.all()[5:10] --> esto devuelve los objetos del sexto al décimo

        Ejemplo para insertar un registro

        1° Paso recuperar el autor (una instancia) --> this_author = Author.objects.get(id=2)
        2° Paso creamos un nuevo registro my_book = Book.objects.create(title="Little Women", author=this_author)	# establecer el autor recuperado como el autor de un nuevo libro

        # o en una línea...
        my_book = Book.objects.create(title="Little Women", author=Author.objects.get(id=2)

        Ejemplo de actualización
        
        libro_recuperado = Book.objects.get(id=1)
        libro_recuperado.title = "Nuevo título"
        libro_recuperado.save()

        Ejmplo de eliminación
        1° Foma larga
        libro_recuperado = Book.objects.get(id=1)
        libro_recuperado.delete()

        2° Forma corta
        Book.objects.get(id=1).delete()

        '''
    '''
    select_related
    (https://docs.djangoproject.com/en/6.0/ref/models/querysets/#django.db.models.query.QuerySet.select_related)

    Devuelve un QuerySet que "seguirá" las relaciones de clave externa (clave foranea), 
    seleccionando datos adicionales de objetos relacionados al ejecutar su consulta. 
    Esto mejora el rendimiento, ya que genera una consulta más compleja, 
    pero evita que el uso posterior de relaciones de clave externa requiera 
    consultas a la base de datos.
    '''
    if request.method == "POST":
        form = BookForm(request.POST)

        if form.is_valid():
            try:
                
                form.save()
                messages.success(request, "Libro creado exitosamente")
                return redirect("books")
            except IntegrityError:
                messages.error(request, "El libro ya existe")
        else:
            messages.error(request, "Por favor, corrige los errores")
    else:
        form = BookForm()         
    
    libros = Book.objects.select_related("author").order_by("title")
    context= {
        "libros": libros,
        "form": form
    }

    return render(request, "books/books_list.html", context)


@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"]) 
def authors_create(request):

    if request.method == "POST":
        form = AuthorForm(request.POST)

        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Autor creado exitosamente")
                return redirect("authors")
            except IntegrityError:
                messages.error(request, "El autor ya existe")
        else:
            messages.error(request, "Por favor, corrige los errores")
    else:
        form = AuthorForm()

    context={
        "form":form, 
        "modo":"crear"
    }

    return render(request, "forms/authors_form.html", context)


@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"]) 
def authors_update(request, pk):
    autor = get_object_or_404(Author, id=pk)
 
    if request.method == "POST":
        form = AuthorForm(request.POST, instance=autor)

        if form.is_valid():
            try:
              
                form.save()
                messages.success(request, "Autor actualizado exitosamente")
                return redirect("authors")
            except IntegrityError:
                messages.error(request, "El autor ya existe")
            except Exception as e:
                messages.error(request, f"Error inesperado al guardar: {e}")
        else:
            messages.warning(request, "Por favor, corrige los errores del formulario.")
    else:
        form = AuthorForm(instance=autor)
    
    autores = Author.objects.all().order_by('name')

    context = {
        "autores":autores,
        "form":form, 
        "modo":"editar",
        "mostrar_modal": True
        }

    return render(request, "author/page.html",context)

@login_required
@require_POST
@transaction.atomic
def authors_delete(request, pk):
    autor = get_object_or_404(Author, id=pk)
    nombre = autor.name 

    try:
        autor.delete()
        messages.success(request, f"Autor {nombre} eliminado")

    except models.ProtectedError:
        messages.error(request, "No se puede borrar este autor porque tiene libros asociados.")
     
    except Exception as e:
            messages.error(request, f"Error inesperado al eliminar: {e}")
   
    return redirect("authors")


@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"]) 
def books_update(request, pk):
    libros = Book.objects.select_related("author").order_by("title")

    if request.method == "POST":

            try:
                libro = Book.objects.select_for_update().get(id=pk)
                form = BookForm(request.POST, instance=libro)

                if form.is_valid():
                    form.save()
                    messages.success(request, "Libro actualizado de manera correcta")
                    return redirect("books")
                else:
                    messages.warning(request, "Por favor, corrige los errores del formulario.")

            except Book.DoesNotExist:
                messages.error(request, "El libro ya no existe.")
                return redirect("books")
            except IntegrityError:
                messages.error(request, "El libro ya existe")
            except Exception as e:
                messages.error(request, f"Error inesperado al guardar: {e}")
    else:
        libro = get_object_or_404(Book, id=pk)
        form = BookForm(instance=libro)

    context = {
        "libros":libros,
        "form":form, 
        "modo":"editar",
        "mostrar_modal": True}

    return render(request, "books/books_list.html",context)


@login_required
@require_POST
@transaction.atomic
def books_delete(request, pk):
    libro = get_object_or_404(Book, id=pk)
    titulo_libro = libro.title 
    try:
       
        libro.delete()
        messages.success(request, f"Libro {titulo_libro} eliminado")

    except Exception as e:
            messages.error(request, f"Error inesperado al eliminar: {e}")
   
    return redirect("books")

@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"]) 
def publichers_list(request):

    if request.method == "POST":
        form = PublisherForm(request.POST)

        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Publicación creada exitosamente")
                return redirect("publisher")
            except IntegrityError:
                messages.error(request, "La publicación ya existe")
        else:
            messages.error(request, "Por favor, corrige los errores")
    else:
        form = PublisherForm()
    
    publishers = Publisher.objects.annotate(total_libros=Count("books")).values("id", "name", "total_libros")#SELECT *
    publishers = list(publishers)
    
    context= {
        "publishers": publishers,
        "form_publisher":form,
        "modo":"crear" ,
    }

    return render(request, "publisher/publisher_list.html", context)

@login_required
@transaction.atomic
@require_http_methods(["GET", "POST"])
def publisher_update(request, pk):
    publicacion = get_object_or_404(Publisher, id=pk)
    publishers = Publisher.objects.annotate(total_libros=Count("books")).values("id", "name", "total_libros")#SELECT * FROM Authors
    publishers = list(publishers)


    if request.method == "POST":
        form = PublisherForm(request.POST, instance=publicacion)

        if form.is_valid():
            form.save()
            messages.success(request, "Publicación actualizada de manera correcta")
            return redirect("publisher")

        messages.error(request, "No fue posible actualizar la publicación")    
        context = {
            'publishers' : publishers,
            'modo': 'editar',
            'form_publisher': form,
            'mostrar_modal': True
            }
        return render(request, "publisher/publisher_list.html", context)

    form = PublisherForm(instance=publicacion)
    context = {
        'publishers' : publishers,
        'modo': 'editar',
        'form_publisher': form,
        'mostrar_modal': True
    }
    return render(request, "publisher/publisher_list.html", context)

@login_required
@transaction.atomic
@require_POST
def publisher_delete(request, pk):
    try:
        publicacion = get_object_or_404(Publisher, id=pk)
        publicacion.delete()
        messages.success(request, "Publicación eliminada correctamente")
    except Exception:
        messages.error(request, "Ocurrió un error al intentar eliminar la publicación")
    
    return redirect("publisher")