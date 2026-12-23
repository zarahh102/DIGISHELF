
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.db.models import Q, Avg
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import date, timedelta

from .models import (
    Book,
    Favourite,
    RecentlyViewed,
    Review,
    BookIssue,
    ReadingActivity,
    QuizResult
)
from .forms import BookForm


# CALCULATE READING STREAK
def calculate_reading_streak(user):
    reading_dates = set(
        ReadingActivity.objects.filter(
            user=user
        ).values_list('read_date', flat=True)
    )

    today = timezone.localdate()

    if today in reading_dates:
        current_date = today
    elif today - timedelta(days=1) in reading_dates:
        current_date = today - timedelta(days=1)
    else:
        return 0

    streak = 0

    while current_date in reading_dates:
        streak += 1
        current_date -= timedelta(days=1)

    return streak


# HOME PAGE
def home(request):
    query = request.GET.get('q', '')
    selected_category = request.GET.get('category', '')

    books = Book.objects.all()

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(category__icontains=query) |
            Q(description__icontains=query)
        )

    if selected_category:
        books = books.filter(category=selected_category)

    categories = Book.objects.values_list(
        'category', flat=True
    ).distinct().order_by('category')

    favourite_ids = []

    if request.user.is_authenticated:
        favourite_ids = Favourite.objects.filter(
            user=request.user
        ).values_list('book_id', flat=True)

    return render(request, 'index.html', {
        'books': books,
        'query': query,
        'categories': categories,
        'selected_category': selected_category,
        'favourite_ids': favourite_ids
    })


# USER REGISTRATION
def register(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            error = 'Passwords do not match.'
        elif User.objects.filter(username=username).exists():
            error = 'Username already exists.'
        elif User.objects.filter(email=email).exists():
            error = 'Email already registered.'
        else:
            User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            return redirect('home')

    return render(request, 'register.html', {'error': error})


# USER LOGIN
def login_view(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect('home')
        else:
            error = 'Invalid username or password.'

    return render(request, 'login.html', {'error': error})


# USER LOGOUT
def logout_view(request):
    logout(request)
    return redirect('home')


# BOOK DETAILS
def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    is_favourite = False
    user_review = None
    active_issue = None
    has_read_today = False

    if request.user.is_authenticated:
        RecentlyViewed.objects.update_or_create(
            user=request.user,
            book=book
        )

        is_favourite = Favourite.objects.filter(
            user=request.user,
            book=book
        ).exists()

        user_review = Review.objects.filter(
            user=request.user,
            book=book
        ).first()

        active_issue = BookIssue.objects.filter(
            user=request.user,
            book=book,
            status='Issued'
        ).first()

        has_read_today = ReadingActivity.objects.filter(
            user=request.user,
            read_date=timezone.localdate()
        ).exists()

    reviews = Review.objects.filter(
        book=book
    ).select_related('user')

    average_rating = reviews.aggregate(
        average=Avg('rating')
    )['average']

    return render(request, 'book_detail.html', {
        'book': book,
        'is_favourite': is_favourite,
        'reviews': reviews,
        'user_review': user_review,
        'average_rating': average_rating,
        'total_reviews': reviews.count(),
        'active_issue': active_issue,
        'has_read_today': has_read_today
    })


# MARK BOOK AS READ TODAY
@login_required
@require_POST
def mark_book_read(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    ReadingActivity.objects.get_or_create(
        user=request.user,
        read_date=timezone.localdate()
    )

    return redirect('book_detail', book_id=book.id)


# SUBMIT BOOK REVIEW
@login_required
@require_POST
def submit_review(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '').strip()

    if rating in ['1', '2', '3', '4', '5'] and comment:
        Review.objects.update_or_create(
            user=request.user,
            book=book,
            defaults={
                'rating': int(rating),
                'comment': comment
            }
        )

    return redirect('book_detail', book_id=book.id)


# ADD OR REMOVE FAVOURITE
@login_required
@require_POST
def toggle_favourite(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    favourite, created = Favourite.objects.get_or_create(
        user=request.user,
        book=book
    )

    if not created:
        favourite.delete()

    return redirect('book_detail', book_id=book.id)


# USER DASHBOARD
@login_required
def dashboard(request):
    books = Book.objects.all()

    favourite_books = Book.objects.filter(
        favourite__user=request.user
    )

    recently_viewed_books = Book.objects.filter(
        recentlyviewed__user=request.user
    ).order_by('-recentlyviewed__viewed_at')

    issued_books = BookIssue.objects.filter(
        user=request.user,
        status='Issued'
    ).select_related('book')

    returned_books = BookIssue.objects.filter(
        user=request.user,
        status='Returned'
    ).select_related('book')

    overdue_books = BookIssue.objects.filter(
        user=request.user,
        status='Issued',
        due_date__lt=date.today()
    ).select_related('book')

    for issue in overdue_books:
        issue.days_overdue = (
            date.today() - issue.due_date
        ).days

    reading_streak = calculate_reading_streak(request.user)

    total_reading_days = ReadingActivity.objects.filter(
        user=request.user
    ).count()

    quiz_results = QuizResult.objects.filter(
        user=request.user
    ).select_related('book').order_by('-completed_at')

    return render(request, 'dashboard.html', {
        'books': books,
        'favourite_books': favourite_books,
        'recently_viewed_books': recently_viewed_books,
        'issued_books': issued_books,
        'returned_books': returned_books,
        'overdue_books': overdue_books,
        'reading_streak': reading_streak,
        'total_reading_days': total_reading_days,
        'quiz_results': quiz_results
    })


# BORROW A BOOK
@login_required
@require_POST
def issue_book(request, book_id):
    with transaction.atomic():
        book = get_object_or_404(
            Book.objects.select_for_update(),
            id=book_id
        )

        already_issued = BookIssue.objects.filter(
            book=book,
            status='Issued'
        ).exists()

        if already_issued:
            return redirect('book_detail', book_id=book.id)

        BookIssue.objects.create(
            user=request.user,
            book=book,
            due_date=date.today() + timedelta(days=14),
            status='Issued'
        )

    return redirect('book_detail', book_id=book.id)


# RETURN A BOOK
@login_required
@require_POST
def return_book(request, issue_id):
    book_issue = get_object_or_404(
        BookIssue,
        id=issue_id,
        user=request.user,
        status='Issued'
    )

    book_issue.status = 'Returned'
    book_issue.return_date = date.today()
    book_issue.save()

    return redirect('dashboard')


# CUSTOM ADMIN DASHBOARD
@staff_member_required
def admin_dashboard(request):
    total_books = Book.objects.count()
    total_users = User.objects.count()

    borrowed_books = BookIssue.objects.filter(
        status='Issued'
    ).count()

    available_books = Book.objects.exclude(
        bookissue__status='Issued'
    ).distinct().count()

    overdue_books = BookIssue.objects.filter(
        status='Issued',
        due_date__lt=date.today()
    ).count()

    total_reviews = Review.objects.count()

    return render(request, 'admin_dashboard.html', {
        'total_books': total_books,
        'total_users': total_users,
        'available_books': available_books,
        'borrowed_books': borrowed_books,
        'overdue_books': overdue_books,
        'total_reviews': total_reviews,
    })


# MANAGE ALL BOOKS
@staff_member_required
def manage_books(request):
    books = Book.objects.all().order_by('-id')

    return render(request, 'manage_books.html', {
        'books': books
    })


# ADD NEW BOOK
@staff_member_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect('manage_books')
    else:
        form = BookForm()

    return render(request, 'book_form.html', {
        'form': form,
        'page_title': 'Add New Book'
    })


# EDIT EXISTING BOOK
@staff_member_required
def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if request.method == 'POST':
        form = BookForm(
            request.POST,
            request.FILES,
            instance=book
        )

        if form.is_valid():
            form.save()
            return redirect('manage_books')
    else:
        form = BookForm(instance=book)

    return render(request, 'book_form.html', {
        'form': form,
        'page_title': 'Edit Book'
    })


# DELETE BOOK
@staff_member_required
@require_POST
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()

    return redirect('manage_books')
