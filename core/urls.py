from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from api.views import (
    RecursoViewSet, ReporteFugaViewSet, UserViewSet, login_view, registro_view,
    dashboard_view, perfil_view, recuperar_contraseña_view,
    verificar_2fa_view, notificaciones_view
)

# 1. Configuración del Router para tus ViewSets
router = DefaultRouter()
router.register(r'resources', RecursoViewSet, basename='recurso')
router.register(r'reportes-fuga', ReporteFugaViewSet, basename='reportefuga')
router.register(r'users', UserViewSet, basename='user')

# 2. Lista de URLPatterns unificada
urlpatterns = [
    # Páginas HTML
    path('', login_view, name='login'),
    path('login/', login_view, name='login_page'),
    path('registro/', registro_view, name='registro'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('perfil/', perfil_view, name='perfil'),
    path('notificaciones/', notificaciones_view, name='notificaciones'),
    path('recuperar-contraseña/', recuperar_contraseña_view, name='recuperar_contraseña'),
    path('verificar-2fa/', verificar_2fa_view, name='verificar_2fa'),

    # Panel de administración
    path('admin/', admin.site.urls),

    # Interfaz navegable de DRF (Permite iniciar sesión en la web)
    path('api-auth/', include('rest_framework.urls')),

    # Rutas automáticas de tu API
    path('api/', include(router.urls)),

    # Rutas para la autenticación JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
]
