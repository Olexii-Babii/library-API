from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import CreateUserView, ManageUserView

app_name = "users"

urlpatterns = [
    path("user/register/", CreateUserView.as_view(), name="register"),
    path("user/me/", ManageUserView.as_view(), name="manage"),
    path("user/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("user/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
