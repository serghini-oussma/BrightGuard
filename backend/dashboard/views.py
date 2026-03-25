from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.models import User
from dashboard.models import CustomUser
from utils.firebase_handler import get_all_analyses, get_user_analyses
import logging

logger = logging.getLogger(__name__)


@require_http_methods(["GET"])
def index(request):
    """Page d'accueil - Upload si connecté, sinon redirige vers login"""
    if not request.user.is_authenticated:
        return redirect('dashboard:login')
    return render(request, 'dashboard/index.html')


@require_http_methods(["GET"])
def results(request):
    """Page de résultats"""
    return render(request, 'dashboard/results.html')


@login_required(login_url='dashboard:login')
@require_http_methods(["GET"])
def history(request):
    """Page historique des analyses"""
    try:
        raw = get_user_analyses(getattr(request.user, "email", ""))
        analyses = []
        for item in raw:
            d = item.get("data", {})
            analyses.append({
                "id": item.get("id", ""),
                "date": d.get("date", ""),
                "etat": d.get("etat", "---"),
                "confiance": d.get("confiance", 0),
                "urgence": d.get("urgence", "---"),
                "photo_path": d.get("photo_path", ""),
            })
        # Tri décroissant par date
        analyses.sort(key=lambda x: x["date"], reverse=True)
    except Exception as e:
        logger.error(f"Erreur chargement historique: {e}")
        analyses = []
    return render(request, 'dashboard/history.html', {"analyses": analyses})


@login_required(login_url='dashboard:index')
@require_http_methods(["GET"])
def account(request):
    """Page de compte utilisateur"""
    return render(request, 'dashboard/account.html')


@require_http_methods(["POST"])
def logout_view(request):
    """Déconnexion utilisateur"""
    logout(request)
    return redirect('dashboard:login')


@require_http_methods(["GET", "POST"])
def login_view(request):
    """Page de connexion"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        
        if not email or not password:
            return render(request, 'dashboard/login.html', {
                'error': 'Email et mot de passe requis',
                'email': email
            })
        
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard:index')
        else:
            return render(request, 'dashboard/login.html', {
                'error': 'Email ou mot de passe incorrect',
                'email': email
            })
    
    return render(request, 'dashboard/login.html')


@require_http_methods(["GET", "POST"])
def signup_view(request):
    """Page d'inscription"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        address = request.POST.get('address', '').strip()
        password = request.POST.get('password', '').strip()
        password_confirm = request.POST.get('password_confirm', '').strip()
        
        errors = {}
        
        if not email or not first_name or not last_name or not address or not password:
            errors['required'] = 'Tous les champs sont requis'
        elif password != password_confirm:
            errors['password'] = 'Les mots de passe ne correspondent pas'
        elif len(password) < 6:
            errors['password_length'] = 'Le mot de passe doit contenir au moins 6 caractères'
        elif CustomUser.objects.filter(email=email).exists():
            errors['email_exists'] = 'Cet email est déjà utilisé'
        
        if errors:
            return render(request, 'dashboard/signup.html', {
                'errors': errors,
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'address': address
            })
        
        # Créer l'utilisateur
        try:
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                address=address
            )
            # Connecter l'utilisateur automatiquement
            login(request, user)
            return redirect('dashboard:index')
        except Exception as e:
            logger.error(f"Erreur création utilisateur: {e}")
            return render(request, 'dashboard/signup.html', {
                'errors': {'general': 'Erreur lors de la création du compte'},
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'address': address
            })
    
    return render(request, 'dashboard/signup.html')
