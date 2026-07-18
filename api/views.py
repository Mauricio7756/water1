from rest_framework import viewsets, permissions, status
from rest_framework.permissions import AllowAny # Puedes dejarlo por si lo usas luego, o borrarlo
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.shortcuts import render
from rest_framework.authtoken.models import Token
from api.models import Recurso, ReporteFuga
from api.serializers import RecursoSerializer, UserSerializer
from .serializers import ReporteFugaSerializer

# ==========================================
# Vistas para servir el diseño (HTML)
# ==========================================

def login_view(request):
    """Sirve la página de login."""
    return render(request, 'login.html')

def registro_view(request):
    """Sirve la página de registro."""
    return render(request, 'registro.html')

def dashboard_view(request):
    """Sirve la página del dashboard."""
    return render(request, 'dashboard.html')

def perfil_view(request):
    """Sirve la página de perfil."""
    return render(request, 'perfil.html')

def recuperar_contraseña_view(request):
    """Sirve la página de recuperación de contraseña."""
    return render(request, 'recuperar_contraseña.html')

def verificar_2fa_view(request):
    """Sirve la página de verificación 2FA."""
    return render(request, 'verificar_2fa.html')

def notificaciones_view(request):
    """Sirve la página de notificaciones."""
    return render(request, 'notificaciones.html')


# ==========================================
# ViewSets REST API
# ==========================================

class RecursoViewSet(viewsets.ModelViewSet):
    queryset = Recurso.objects.all()
    serializer_class = RecursoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user if not self.request.user.is_anonymous else None)
        
        
class ReporteFugaViewSet(viewsets.ModelViewSet):
    queryset = ReporteFuga.objects.all()
    serializer_class = ReporteFugaSerializer
    
    #  CORREGIDO: Ahora sí está protegido. 
    # Cualquiera puede ver los reportes (GET), pero solo usuarios logueados pueden crear uno (POST).
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        # Al estar protegido por IsAuthenticatedOrReadOnly, Django garantiza que 
        # para llegar a este punto el usuario YA inició sesión. 
        # 'self.request.user' nunca será anónimo aquí.
        serializer.save(owner=self.request.user)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def registro(self, request):
        """Crear nuevo usuario."""
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')

        if not username or not password:
            return Response({'error': 'Username y password son requeridos'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'El usuario ya existe'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, password=password, email=email)
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'token': token.key,
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def perfil(self, request):
        """Obtener perfil del usuario autenticado."""
        user = request.user
        return Response({
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'primera_fecha_login': user.date_joined,
        })