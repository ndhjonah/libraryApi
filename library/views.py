from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Book
from .serializers import BookSerializer, LoanSerializer


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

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
