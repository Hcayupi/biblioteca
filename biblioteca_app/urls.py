from django.urls import path
from .views import (login_view,logout_view,authors_page,register_view,authors_api,
                    publichers_list, books_list, 
                    authors_create, authors_update,
                    authors_delete, books_update, books_delete, publisher_update,publisher_delete)

urlpatterns = [
    path("", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("register/",register_view, name="register"),
    path("authors/", authors_page, name="authors"),
    path("authors/new", authors_create, name="authors_create"),
    path("authors/<int:pk>/edit", authors_update, name="authors_update"),
    path("authors/<int:pk>/delete", authors_delete, name="authors_delete"),
    
    path("books/", books_list, name="books"),
    path("books/<int:pk>/edit", books_update, name="books_update"),
    path("books/<int:pk>/delete", books_delete, name="books_delete"),

    path("publisher/", publichers_list, name="publisher"),
    path("publishers/<int:pk>/edit/", publisher_update, name="publisher_update"),
    path("publishers/<int:pk>/delete/", publisher_delete, name="publisher_delete"),

    path("api/authors/", authors_api, name="authors_api"),

]
