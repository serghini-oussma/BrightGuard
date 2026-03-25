from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class CustomUserManager(BaseUserManager):
    """Manager personnalisé pour CustomUser avec authentification par email"""
    
    def create_user(self, email, password, first_name='', last_name='', address=''):
        """Crée un utilisateur normal"""
        if not email:
            raise ValueError('L\'email est requis')
        
        user = self.model(
            email=self.normalize_email(email),
            first_name=first_name,
            last_name=last_name,
            address=address,
            username=email  # Pour compatibilité Django
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password, first_name='', last_name='', address=''):
        """Crée un superutilisateur"""
        user = self.create_user(email, password, first_name, last_name, address)
        user.is_admin = True
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user
    
    def get_by_natural_key(self, email):
        """Retrouve un utilisateur par email (clé naturelle)"""
        return self.get(email=email)


class CustomUser(AbstractUser):
    """Modèle utilisateur personnalisé avec authentification par email"""
    email = models.EmailField(unique=True)
    address = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'address']
    
    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
    
    def __str__(self):
        return self.email

