import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from django.urls import reverse
from rest_framework.test import APIClient
from books.models import Book
from borrowings.models import Borrowing
from borrowings.serializers import (
    BorrowingListSerializer,
    BorrowingListAdminSerializer,
    BorrowingSerializer,
    BorrowingReturnSerializer,
)

BORROWINGS_URL = reverse("borrowings:borrowing-list")


def sample_book(**params):
    defaults = {
        "title": "Sample Book",
        "author": "Test Author",
        "cover": "Hard",
        "inventory": 10,
        "daily_fee": 0.5,
    }
    defaults.update(params)
    return Book.objects.create(**defaults)


def sample_user(**params):
    defaults = {"email": "testemail@gmail.com", "password": "test1234"}
    defaults.update(params)
    return get_user_model().objects.create_user(**defaults)


def sample_borrowing(**params):
    if "user" in params:
        user = params["user"]
    else:
        user = sample_user()
    defaults = {
        "expected_return_date": (datetime.date.today() + datetime.timedelta(days=3)),
        "book": sample_book(),
        "user": user,
    }
    defaults.update(params)
    return Borrowing.objects.create(**defaults)


class UnauthenticatedUserBorrowingTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book = sample_book()
        self.user = sample_user(email="testuser1@gmail.com")
        self.borrowing = sample_borrowing()

    def test_unauthenticated_user_borrowings_list(self):
        response = self.client.get(BORROWINGS_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unauthenticated_user_borrowings_retrieve(self):
        response = self.client.get(BORROWINGS_URL + "1/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unauthenticated_user_borrowings_create(self):
        data = {
            "expected_return_date": (
                datetime.date.today() + datetime.timedelta(days=3)
            ),
            "book": self.book.id,
            "user": self.user.id,
        }
        response = self.client.post(BORROWINGS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedUserBorrowingTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book = sample_book()
        self.user = sample_user(email="testuser1@gmail.com")
        self.client.force_authenticate(self.user)
        self.borrowing = sample_borrowing(user=self.user)
        sample_borrowing(user=self.user)
        sample_borrowing(user=sample_user(email="user3@gmail.com"))
        sample_borrowing(user=sample_user(email="user4@gmail.com"))
        sample_borrowing(user=sample_user(email="user5@gmail.com"))
        sample_borrowing(
            user=self.user,
            actual_return_date=(datetime.date.today() + datetime.timedelta(days=2)),
        )
        sample_borrowing(
            user=self.user,
            actual_return_date=(datetime.date.today() + datetime.timedelta(days=3)),
        )

    def test_authenticated_user_borrowings_own_list(self):
        response = self.client.get(BORROWINGS_URL)
        borrowings = Borrowing.objects.filter(user=self.user)
        serializer = BorrowingListSerializer(borrowings, many=True)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(serializer.data, response.data)

    def test_authenticated_user_borrowings_retrieve(self):
        response = self.client.get(
            reverse("borrowings:borrowing-detail", kwargs={"pk": 1})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_authenticated_user_borrowings_create(self):
        data = {
            "expected_return_date": (
                datetime.date.today() + datetime.timedelta(days=3)
            ),
            "book": self.book.id,
            "user": self.user.id,
        }
        response = self.client.post(BORROWINGS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_authenticated_user_borrowings_return_book_action(self):
        data = {
            "actual_return_date": (datetime.date.today() + datetime.timedelta(days=2)),
        }
        response = self.client.put(
            reverse("borrowings:borrowing-detail", kwargs={"pk": 1}) + "return-book/",
            data,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_authenticated_user_borrowings_by_is_active_parameter(self):
        response = self.client.get(BORROWINGS_URL + "?is_active=True")
        borrowings = Borrowing.objects.filter(actual_return_date=None, user=self.user)
        serializer = BorrowingListSerializer(borrowings, many=True)
        self.assertEqual(response.data, serializer.data)


class AdminUserBorrowingTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book = sample_book()
        self.user = get_user_model().objects.create_superuser(
            email="super@gmail.com", password="1234test"
        )
        self.client.force_authenticate(self.user)
        self.test_user = sample_user(email="user3@gmail.com")
        self.borrowing = sample_borrowing(user=self.user)
        sample_borrowing(user=self.user)
        sample_borrowing(user=self.test_user)
        sample_borrowing(user=self.test_user)
        sample_borrowing(user=sample_user(email="user5@gmail.com"))
        sample_borrowing(
            user=self.user,
            actual_return_date=(datetime.date.today() + datetime.timedelta(days=2)),
        )
        sample_borrowing(
            user=self.user,
            actual_return_date=(datetime.date.today() + datetime.timedelta(days=3)),
        )

    def test_admin_user_borrowings_list_all_users(self):
        response = self.client.get(BORROWINGS_URL)
        borrowings = Borrowing.objects.all()
        serializer = BorrowingListAdminSerializer(borrowings, many=True)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(serializer.data, response.data)

    def test_admin_user_borrowings_retrieve(self):
        response = self.client.get(
            reverse("borrowings:borrowing-detail", kwargs={"pk": 1})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_user_borrowings_create(self):
        data = {
            "expected_return_date": (
                datetime.date.today() + datetime.timedelta(days=3)
            ),
            "book": self.book.id,
            "user": self.user.id,
        }
        response = self.client.post(BORROWINGS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_user_borrowings_return_book_action(self):
        data = {
            "actual_return_date": (datetime.date.today() + datetime.timedelta(days=2)),
        }
        response = self.client.put(
            reverse("borrowings:borrowing-detail", kwargs={"pk": 1}) + "return-book/",
            data,
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_user_borrowings_list_with_parameters(self):
        response = self.client.get(BORROWINGS_URL + "?is_active=True&user_id=2")
        borrowings = Borrowing.objects.filter(
            actual_return_date=None, user=self.test_user
        )
        serializer = BorrowingListAdminSerializer(borrowings, many=True)
        self.assertEqual(response.data, serializer.data)


class BookModelMethodsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_str_method(self):
        borrowing = sample_borrowing()

        self.assertEqual(
            str(borrowing),
            f"{borrowing.user} - {borrowing.book} - {borrowing.borrow_date}",
        )


class BorrowingSerializerTestCase(TestCase):
    def setUp(self):
        self.user = sample_user()
        self.book = sample_book()
        self.valid_data = {
            "book": self.book.id,
            "expected_return_date": (
                datetime.date.today() + datetime.timedelta(days=3)
            ),
        }

        self.invalid_data = {
            "book": self.book.id,
            "expected_return_date": (
                datetime.date.today() - datetime.timedelta(days=3)
            ),
        }

    def test_serializer_with_valid_data(self):
        serializer = BorrowingSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid())
        instance = serializer.save(user=self.user)
        self.assertEqual(instance.book.id, self.valid_data["book"])
        self.assertEqual(Borrowing.objects.count(), 1)

    def test_serializer_with_invalid_data(self):
        serializer = BorrowingSerializer(data=self.invalid_data)

        self.assertFalse(serializer.is_valid())
        self.assertEqual(Borrowing.objects.count(), 0)

    def test_serializer_output_data(self):
        borrowing = sample_borrowing(user=sample_user(email="testadmin@gmail.com"))
        serializer = BorrowingSerializer(borrowing)
        expected_data = {
            "id": borrowing.id,
            "book": borrowing.book.id,
            "expected_return_date": str(
                (datetime.date.today() + datetime.timedelta(days=3))
            ),
        }

        self.assertEqual(serializer.data, expected_data)


class BorrowingListSerializerTestCase(TestCase):
    def setUp(self):
        self.user = sample_user()
        self.book = sample_book()

    def test_serializer_output_data(self):
        borrowing = sample_borrowing(user=sample_user(email="testadmin@gmail.com"))
        serializer = BorrowingListSerializer(borrowing)
        expected_data = {
            "id": borrowing.id,
            "book": {
                "id": 2,
                "title": "Sample Book",
                "author": "Test Author",
                "cover": "Hard",
                "inventory": 10,
                "daily_fee": "0.50",
            },
            "borrow_date": str(datetime.date.today()),
            "expected_return_date": str(
                (datetime.date.today() + datetime.timedelta(days=3))
            ),
            "actual_return_date": None,
        }

        self.assertEqual(serializer.data, expected_data)


class BorrowingListAdminSerializerTestCase(TestCase):

    def test_serializer_output_data(self):
        borrowing = sample_borrowing(user=sample_user(email="testadmin@gmail.com"))
        serializer = BorrowingListAdminSerializer(borrowing)
        expected_data = {
            "id": borrowing.id,
            "book": {
                "id": 1,
                "title": "Sample Book",
                "author": "Test Author",
                "cover": "Hard",
                "inventory": 10,
                "daily_fee": "0.50",
            },
            "user": borrowing.user.id,
            "borrow_date": str(datetime.date.today()),
            "expected_return_date": str(
                (datetime.date.today() + datetime.timedelta(days=3))
            ),
            "actual_return_date": None,
        }

        self.assertEqual(serializer.data, expected_data)


class BorrowingReturnSerializerTestCase(TestCase):
    def setUp(self):
        self.user = sample_user()
        self.book = sample_book()
        self.valid_data = {
            "actual_return_date": (datetime.date.today() + datetime.timedelta(days=3)),
        }

        self.invalid_data = {
            "actual_return_date": (datetime.date.today() - datetime.timedelta(days=3)),
        }
        self.borrowing = sample_borrowing(
            user=self.user,
            book=self.book,
        )

    def test_serializer_with_valid_data(self):
        borrowing = Borrowing.objects.get(pk=self.borrowing.id)
        serializer = BorrowingReturnSerializer(data=self.valid_data, instance=borrowing)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.assertEqual(
            borrowing.actual_return_date, self.valid_data["actual_return_date"]
        )

    def test_serializer_with_invalid_data(self):
        borrowing = Borrowing.objects.get(pk=self.borrowing.id)
        serializer = BorrowingReturnSerializer(
            data=self.invalid_data, instance=borrowing
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(borrowing.actual_return_date, None)
