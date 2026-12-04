
from datetime import date

from django.contrib import admin
from .models import Book, BookIssue, Favourite, RecentlyViewed, Review


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'author',
        'category',
        'published_year',
        'availability_status'
    )

    list_filter = ('category', 'published_year')

    search_fields = (
        'title',
        'author',
        'category',
        'description'
    )

    ordering = ('title',)

    @admin.display(description='Availability')
    def availability_status(self, obj):
        if obj.is_available:
            return 'Available'
        return 'Borrowed'


@admin.register(BookIssue)
class BookIssueAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'book',
        'issue_date',
        'due_date',
        'return_date',
        'status',
        'is_overdue'
    )

    list_filter = ('status', 'issue_date', 'due_date')

    search_fields = (
        'user__username',
        'book__title',
        'book__author'
    )

    @admin.display(boolean=True, description='Overdue')
    def is_overdue(self, obj):
        return (
            obj.status == 'Issued'
            and obj.due_date < date.today()
        )


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'added_on')
    search_fields = ('user__username', 'book__title')


@admin.register(RecentlyViewed)
class RecentlyViewedAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'viewed_at')
    search_fields = ('user__username', 'book__title')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'book__title', 'comment')
