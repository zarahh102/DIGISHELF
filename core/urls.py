
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path(
        'book/<int:book_id>/',
        views.book_detail,
        name='book_detail'
    ),

    path('dashboard/', views.dashboard, name='dashboard'),

    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'manage-books/',
        views.manage_books,
        name='manage_books'
    ),

    path(
        'add-book/',
        views.add_book,
        name='add_book'
    ),

    path(
        'edit-book/<int:book_id>/',
        views.edit_book,
        name='edit_book'
    ),

    path(
        'delete-book/<int:book_id>/',
        views.delete_book,
        name='delete_book'
    ),

    path(
        'book/<int:book_id>/favourite/',
        views.toggle_favourite,
        name='toggle_favourite'
    ),

    path(
        'book/<int:book_id>/review/',
        views.submit_review,
        name='submit_review'
    ),

    path(
        'book/<int:book_id>/issue/',
        views.issue_book,
        name='issue_book'
    ),

    path(
        'book/<int:book_id>/mark-read/',
        views.mark_book_read,
        name='mark_book_read'
    ),

    path(
        'return/<int:issue_id>/',
        views.return_book,
        name='return_book'
    ),
]
