from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient
from books.models import Book
from books.serializers import BookSerializer

BOOKS_URL = reverse("books:book-list")

def sample_book(**params):
    defaults = {
        "title": "Sample Book",
        "author": "Test Author",
        "cover": "Hard",
        "inventory": 10,
        "daily_fee": 0.5
    }
    defaults.update(params)
    return Book.objects.create(**defaults)

class UnauthenticatedUserBookTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        sample_book()

    def test_unauthenticated_user_books_list(self):
        response = self.client.get(BOOKS_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_unauthenticated_user_books_retrieve(self):
        response = self.client.get(BOOKS_URL + "1/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unauthenticated_user_books_create(self):
        data = {
            "title": "Sample Book 2",
            "author": "Test Author 2",
            "cover": "Hard",
            "inventory": 10,
            "daily_fee": 0.5
        }
        response = self.client.post(BOOKS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedUserBookTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="testuser@gmail.com",
            password="test1234"
        )
        self.client.force_authenticate(self.user)
        sample_book()

    def test_authenticated_user_books_list(self):
        response = self.client.get(BOOKS_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_authenticated_user_books_retrieve(self):
        response = self.client.get(BOOKS_URL + "1/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_authenticated_user_books_create(self):
        data = {
            "title": "Sample Book 2",
            "author": "Test Author 2",
            "cover": "Hard",
            "inventory": 10,
            "daily_fee": 0.5
        }
        response = self.client.post(BOOKS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

class AdminUserBookTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_superuser(
            email="testuser@gmail.com",
            password="test1234"
        )
        self.client.force_authenticate(self.user)
        sample_book()

    def test_admin_user_books_list(self):
        response = self.client.get(BOOKS_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_user_books_retrieve(self):
        response = self.client.get(BOOKS_URL + "1/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_user_books_create(self):
        data = {
            "title": "Sample Book 2",
            "author": "Test Author 2",
            "cover": "Hard",
            "inventory": 10,
            "daily_fee": 0.5
        }
        response = self.client.post(BOOKS_URL, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

class BookModelMethodsTestCase(TestCase):
    def setUp(self):
        self.book = sample_book()

    def test_str_method(self):
        self.assertEqual(str(sample_book()), f"{self.book.title} by {self.book.author}")


class BookSerializerTestCase(TestCase):
    def setUp(self):
        self.data = {
            "title": "Sample Book 2",
            "author": "Test Author 2",
            "cover": "Hard",
            "inventory": 10,
            "daily_fee": 0.5
        }
        self.invalid_data = {
            "title": "Sample Book 3",
            "cover": "Hard",
            "daily_fee": 0.6
        }

    def test_serializer_with_valid_data(self):
        serializer = BookSerializer(data=self.data)

        self.assertTrue(serializer.is_valid())
        instance = serializer.save()
        self.assertEqual(instance.title, self.data["title"])
        self.assertEqual(Book.objects.count(), 1)

    def test_serializer_with_invalid_data(self):
        serializer = BookSerializer(data=self.invalid_data)

        self.assertFalse(serializer.is_valid())
        self.assertEqual(Book.objects.count(), 0)

    def test_serializer_output_data(self):
        book = sample_book()
        serializer = BookSerializer(book)
        expected_data = {
            "id": book.id,
            "title": "Sample Book",
            "author": "Test Author",
            "cover": "Hard",
            "inventory": 10,
            "daily_fee": "0.50"
        }

        self.assertEqual(serializer.data, expected_data)
