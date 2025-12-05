from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import GenericViewSet

from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, BorrowingListSerializer, BorrowingListAdminSerializer


class BorrowingViewSet(GenericViewSet,
                       mixins.CreateModelMixin,
                       mixins.ListModelMixin,):
    permission_classes = (IsAuthenticated,)
    queryset = Borrowing.objects.all()

    def get_queryset(self):
        if self.request.user.is_staff:
            return self.queryset
        return self.queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action in ("list", "retrieve") and self.request.user.is_staff:
            return BorrowingListAdminSerializer
        elif self.action in ("list", "retrieve"):
            return BorrowingListSerializer
        return BorrowingSerializer

    def perform_create(self, serializer):
        return serializer.save(user=self.request.user)