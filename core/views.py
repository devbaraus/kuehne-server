from django.contrib.auth import login
from drf_spectacular.utils import extend_schema
from knox.auth import TokenAuthentication
from knox.models import AuthToken
from knox.views import LoginView as KnoxLoginView
from rest_framework import permissions
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.response import Response
from rest_framework.views import APIView

from core.serializers import AuthorizedSerializer, AuthUserSerializer


class LoginView(KnoxLoginView):
    permission_classes = (permissions.AllowAny,)

    @extend_schema(request=AuthTokenSerializer, responses=AuthorizedSerializer)
    def post(self, request, format=None):
        serializer = AuthTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        login(request, user)
        _, token = AuthToken.objects.create(user)
        return Response(
            AuthorizedSerializer(
                {
                    "token": token,
                    "user": {
                        "id": user.pk,
                        "username": user.username,
                        "email": user.email,
                        "permissions": sorted(list(user.get_all_permissions())),
                    },
                }
            ).data
        )


class UserView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(responses=AuthUserSerializer)
    def get(self, request):
        user = request.user
        return Response(
            {
                "id": user.pk,
                "username": user.username,
                "email": user.email,
                "permissions": sorted(list(user.get_all_permissions())),
            }
        )
