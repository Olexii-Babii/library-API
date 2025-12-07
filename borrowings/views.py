from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, BorrowingListSerializer, BorrowingListAdminSerializer, \
    BorrowingReturnSerializer


class BorrowingViewSet(GenericViewSet,
                       mixins.CreateModelMixin,
                       mixins.ListModelMixin,
                       mixins.RetrieveModelMixin,):
    permission_classes = (IsAuthenticated,)
    queryset = Borrowing.objects.select_related("book")

    def get_queryset(self):
        queryset = self.queryset

        is_active = self.request.query_params.get("is_active", None)
        user_id = self.request.query_params.get("user_id", None)

        if is_active in ("True", "true"):
            queryset = queryset.filter(actual_return_date__isnull=True)

        if user_id and self.request.user.is_staff:
            user_id = [int(num) for num in user_id.split(",")]
            queryset = queryset.filter(user_id__in=user_id)

        if self.request.user.is_staff:
            return queryset

        return queryset.filter(user=self.request.user)

    @action(detail=True,
            methods=["put"],
            url_path="return-book")

    def return_book(self, request, pk=None):
        book = self.get_object()
        serializer = self.get_serializer(book, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_serializer_class(self):
        if self.action in ("list", "retrieve") and self.request.user.is_staff:
            return BorrowingListAdminSerializer
        elif self.action in ("list", "retrieve"):
            return BorrowingListSerializer
        elif self.action == "return_book":
            return BorrowingReturnSerializer
        return BorrowingSerializer

    def perform_create(self, serializer):
        return serializer.save(user=self.request.user)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="is_active",
                description="Filter by is active or not",
                required=False,
                type=bool),
            OpenApiParameter(
                name="user_id",
                description="Filter by user_id(only for admin)",
                required=False,
                type=int)
        ]
    )
    def list(self, request):
        """Authenticated users can filter result by using is_active parameter.
        Admins also can filter result by using user_id and is_active parameters."""
        return super().list(request)
