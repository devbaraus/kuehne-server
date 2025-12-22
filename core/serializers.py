from rest_framework import serializers


class AuthUserSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField()
    permissions = serializers.ListField(child=serializers.CharField())


class AuthorizedSerializer(serializers.Serializer):
    token = serializers.CharField()
    user = AuthUserSerializer()
