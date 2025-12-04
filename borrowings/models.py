from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.db.models.constraints import CheckConstraint

from books.models import Book


class Borrowing(models.Model):
    borrow_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(null=True, blank=True)
    book = models.ForeignKey(Book,
                             on_delete=models.CASCADE,
                             related_name="borrowings",
                             )
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE,
                             related_name="borrowings")

    def __str__(self):
        return f"{self.user} - {self.book} - {self.borrow_date}"

    class Meta:
        constraints = [
            CheckConstraint(
                check=(Q(expected_return_date__gte=F("borrow_date"))
                       & (Q(actual_return_date__gte=F("borrow_date"))
                          | Q(actual_return_date__isnull=True))),
                name="borrow_dates_validity",
            )
        ]