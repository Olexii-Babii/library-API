from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from books.models import Book
from books.serializers import BookSerializer
from borrowings.models import Borrowing


class BorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "book",
            "expected_return_date",
            "actual_return_date"
        )

    def validate(self, attrs):
        data = super(BorrowingSerializer, self).validate(attrs)
        book = Book.objects.get(pk=data["book"].id)
        if book.inventory <= 0:
            raise ValidationError("Borrowing is not available. No books available")

        return data

    def create(self, validated_data):
        with transaction.atomic():
            book = Book.objects.get(pk=validated_data["book"].id)
            book.inventory -= 1
            book.save()
            borrowing = Borrowing.objects.create(**validated_data)
            return borrowing


class BorrowingListSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "book",
            "borrow_date",
            "expected_return_date",
            "actual_return_date"
        )


class BorrowingListAdminSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "book",
            "user",
            "borrow_date",
            "expected_return_date",
            "actual_return_date"
        )