from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from api.models import Recurso

class UserRegistrationTestCase(TestCase):
    """Pruebas para el endpoint de registro de usuarios."""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/users/registro/'
    
    def test_user_registration_success(self):
        """Prueba registro exitoso de usuario."""
        data = {
            'username': 'test_user',
            'password': 'secure_password123',
            'email': 'test@example.com'
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['username'], 'test_user')
    
    def test_user_registration_missing_username(self):
        """Prueba registro sin usuario."""
        data = {
            'password': 'secure_password123',
            'email': 'test@example.com'
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_registration_duplicate_username(self):
        """Prueba registro con usuario existente."""
        User.objects.create_user(username='existing_user', password='pass')
        
        data = {
            'username': 'existing_user',
            'password': 'secure_password123'
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TokenTestCase(TestCase):
    """Pruebas para autenticación con JWT."""
    
    def setUp(self):
        self.client = APIClient()
        self.token_url = '/api/token/'
        self.user = User.objects.create_user(
            username='test_user',
            password='secure_password123'
        )
    
    def test_obtain_token_success(self):
        """Prueba obtención exitosa de token."""
        data = {
            'username': 'test_user',
            'password': 'secure_password123'
        }
        response = self.client.post(self.token_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_obtain_token_invalid_credentials(self):
        """Prueba obtención de token con credenciales inválidas."""
        data = {
            'username': 'test_user',
            'password': 'wrong_password'
        }
        response = self.client.post(self.token_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class RecursoViewSetTestCase(TestCase):
    """Pruebas para el ViewSet de Recursos."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='test_user',
            password='secure_password123'
        )
        
        # Obtener token
        token_response = self.client.post('/api/token/', {
            'username': 'test_user',
            'password': 'secure_password123'
        })
        self.token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        
        self.recurso_url = '/api/resources/'
    
    def test_create_resource_success(self):
        """Prueba creación exitosa de recurso."""
        data = {
            'titulo': 'Riego de Parques',
            'descripcion': 'Riego diario',
            'completado': False
        }
        response = self.client.post(self.recurso_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['titulo'], 'Riego de Parques')
        self.assertEqual(response.data['owner'], 'test_user')
    
    def test_list_my_resources(self):
        """Prueba listar recursos del usuario."""
        # Crear recurso
        Recurso.objects.create(
            titulo='Recurso 1',
            descripcion='Descripción',
            owner=self.user
        )
        
        response = self.client.get(f'{self.recurso_url}mis_recursos/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['titulo'], 'Recurso 1')
    
    def test_get_statistics(self):
        """Prueba obtención de estadísticas."""
        # Crear recursos
        Recurso.objects.create(
            titulo='Recurso Completado',
            owner=self.user,
            completado=True
        )
        Recurso.objects.create(
            titulo='Recurso Pendiente',
            owner=self.user,
            completado=False
        )
        
        response = self.client.get(f'{self.recurso_url}estadisticas/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_recursos'], 2)
        self.assertEqual(response.data['completados'], 1)
        self.assertEqual(response.data['pendientes'], 1)
    
    def test_delete_resource_success(self):
        """Prueba eliminación exitosa de recurso."""
        recurso = Recurso.objects.create(
            titulo='Recurso a Eliminar',
            owner=self.user
        )
        
        response = self.client.delete(f'{self.recurso_url}{recurso.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Recurso.objects.count(), 0)
    
    def test_delete_resource_permission_denied(self):
        """Prueba que no puedas eliminar recurso de otro usuario."""
        other_user = User.objects.create_user(
            username='other_user',
            password='pass'
        )
        recurso = Recurso.objects.create(
            titulo='Recurso de Otro',
            owner=other_user
        )
        
        response = self.client.delete(f'{self.recurso_url}{recurso.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_update_resource_success(self):
        """Prueba actualización exitosa de recurso."""
        recurso = Recurso.objects.create(
            titulo='Original',
            owner=self.user,
            completado=False
        )
        
        data = {
            'titulo': 'Actualizado',
            'completado': True
        }
        response = self.client.put(f'{self.recurso_url}{recurso.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], 'Actualizado')
        self.assertTrue(response.data['completado'])


class UserProfileTestCase(TestCase):
    """Pruebas para el perfil de usuario."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='test_user',
            email='test@example.com',
            password='secure_password123'
        )
        
        # Obtener token
        token_response = self.client.post('/api/token/', {
            'username': 'test_user',
            'password': 'secure_password123'
        })
        self.token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
    
    def test_get_user_profile(self):
        """Prueba obtención del perfil de usuario."""
        response = self.client.get('/api/users/perfil/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'test_user')
        self.assertEqual(response.data['email'], 'test@example.com')
