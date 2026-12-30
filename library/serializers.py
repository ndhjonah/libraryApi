from rest_framework import serializers

from .models import Book, Loan


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "author", "isbn", "is_available"]
        read_only_fields = ["is_available"]


class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ["id", "book", "borrower_name", "borrowed_at", "returned_at"]
        read_only_fields = ["book", "borrowed_at", "returned_at"]
