from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Book
from .serializers import BookSerializer, LoanSerializer


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def perform_destroy(self, book):
        if not book.is_available:
            raise ValidationError("You cannot delete a borrowed book.")
        book.delete()

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def borrow(self, request, pk=None):
        # lock the row so two people can't borrow the same copy
        book = Book.objects.select_for_update().get(pk=self.get_object().pk)
        if not book.is_available:
            return Response(
                {"detail": "Book is already borrowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = LoanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(book=book)

        book.is_available = False
        book.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="return")
    @transaction.atomic
    def return_book(self, request, pk=None):
        book = Book.objects.select_for_update().get(pk=self.get_object().pk)
        loan = book.loans.filter(returned_at__isnull=True).first()
        if loan is None:
            return Response(
                {"detail": "Book is not borrowed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        loan.returned_at = timezone.now()
        loan.save()

        book.is_available = True
        book.save()
        return Response(LoanSerializer(loan).data)
