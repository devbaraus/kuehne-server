"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import include, path
from django_scalar import views as scalar_views
from drf_spectacular.views import SpectacularAPIView
from knox.views import LogoutView
from rest_framework import routers

from core.views import LoginView, UserView
from shipping.urls import router as core_router

router = routers.DefaultRouter()
router.registry.extend(core_router.registry)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("v1/", include(router.urls)),
    path("v1/auth/login/", LoginView.as_view(), name="knox_login"),
    path("v1/auth/logout/", LogoutView.as_view(), name="knox_logout"),
    path("v1/auth/user/", UserView.as_view(), name="user_info"),
    path("v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("v1/docs/", scalar_views.scalar_viewer, name="scalar_api_docs"),
]
