from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import IsAdmin
from .serializers import LoginSerializer, SignupSerializer, UserSerializer


def _auth_response(user, code=status.HTTP_200_OK):
    token = RefreshToken.for_user(user).access_token
    token["role"] = user.role
    return Response({"token": str(token), "user": UserSerializer(user).data}, status=code)


@api_view(["GET", "HEAD"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok"})


@api_view(["POST"])
@permission_classes([AllowAny])
def signup(request):
    s = SignupSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return _auth_response(s.save(), status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    s = LoginSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    user = authenticate(request, username=s.validated_data["email"].lower(),
                        password=s.validated_data["password"])
    if not user:
        return Response({"detail": "Invalid email or password."}, status=401)
    return _auth_response(user)


@api_view(["GET"])
def me(request):
    return Response(UserSerializer(request.user).data)


@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_ping(request):          # temporary, used to test the role guard
    return Response({"admin": True})