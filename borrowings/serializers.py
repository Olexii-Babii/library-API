import datetime

from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from books.models import Book
from books.serializers import BookSerializer
from borrowings.models import Borrowing
from telegram_bot.create_notification import create_notification


class BorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "book",
            "expected_return_date",
        )

    def validate(self, attrs):
        data = super(BorrowingSerializer, self).validate(attrs)
        book = Book.objects.get(pk=data["book"].id)
        if book.inventory <= 0:
            raise ValidationError("Borrowing is not available. No books available")

        # if data.get("actual_return_date", None):
        #     if data["actual_return_date"] < datetime.date.today():
        #         raise ValidationError("Actual return date must be greater or equal borrow date")

        if data["expected_return_date"] < datetime.date.today():
            raise ValidationError(
                "Expected return date must be greater or equal borrow date"
            )
        return data

    def create(self, validated_data):
        with transaction.atomic():
            book = Book.objects.get(pk=validated_data["book"].id)
            book.inventory -= 1
            book.save()
            borrowing = Borrowing.objects.create(**validated_data)
            create_notification(
                book=borrowing.book.title,
                user=borrowing.user.first_name,
                expected_date=borrowing.expected_return_date,
            )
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
            "actual_return_date",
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
            "actual_return_date",
        )


class BorrowingReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "actual_return_date",
        )

    def validate(self, attrs):
        data = super(BorrowingReturnSerializer, self).validate(attrs)

        if self.instance.actual_return_date is not None:
            raise ValidationError(
                "Returning is not available. Book has already been returned"
            )

        if data["actual_return_date"] < self.instance.borrow_date:
            raise ValidationError(
                "Actual return date must be greater or equal borrow date"
            )
        return data

    def update(self, instance, validated_data):
        with transaction.atomic():
            instance.actual_return_date = validated_data["actual_return_date"]
            book = Book.objects.get(pk=instance.book.id)
            book.inventory += 1
            book.save()
            instance.save()
            return instance
