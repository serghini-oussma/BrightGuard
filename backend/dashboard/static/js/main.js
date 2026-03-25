/**
 * Script principal pour BrightGuard
 */

/**
 * Configuration générale
 */
const API_BASE = '/api';
const PREDICT_ENDPOINT = `${API_BASE}/predict/`;
const EXPORT_ENDPOINT = `${API_BASE}/export/`;
const ANALYSIS_ENDPOINT = `${API_BASE}/analysis/`;

/**
 * Fonction pour montrer un message d'erreur
 */
function showError(message) {
    console.error('Erreur:', message);
    const errorContainer = document.getElementById('errorContainer');
    const errorText = document.getElementById('errorText');
    
    if (errorContainer && errorText) {
        errorText.textContent = message;
        errorContainer.style.display = 'flex';
    }
}

/**
 * Fonction pour cacher les messages d'erreur
 */
function hideError() {
    const errorContainer = document.getElementById('errorContainer');
    if (errorContainer) {
        errorContainer.style.display = 'none';
    }
}

/**
 * Fonction pour sauvegarder les données en sessionStorage
 */
function saveResultsToSession(data) {
    sessionStorage.setItem('analysisResults', JSON.stringify(data));
}

/**
 * Fonction pour récupérer les données depuis sessionStorage
 */
function getResultsFromSession() {
    const data = sessionStorage.getItem('analysisResults');
    return data ? JSON.parse(data) : null;
}

/**
 * Fonction pour naviguer vers la page résultats
 */
function goToResults() {
    window.location.href = '/results/';
}

/**
 * Fonction pour revenir à l'accueil
 */
function goBackToHome() {
    window.location.href = '/';
}

/**
 * Récupérer le token CSRF (pour Django)
 */
function getCsrfToken() {
    const name = 'csrftoken';
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Fonction pour valider le fichier image
 */
function validateImageFile(file) {
    const MAX_SIZE = 10 * 1024 * 1024; // 10MB
    const ALLOWED_TYPES = ['image/jpeg', 'image/jpg', 'image/png'];
    
    if (!ALLOWED_TYPES.includes(file.type)) {
        return { valid: false, error: 'Format non supporté. Utilisez PNG, JPG ou JPEG.' };
    }
    
    if (file.size > MAX_SIZE) {
        return { valid: false, error: 'La taille de l\'image ne doit pas dépasser 10MB.' };
    }
    
    return { valid: true };
}

/**
 * Fonction pour formater la taille de fichier
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

/**
 * Fonction debounce
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ── Theme toggle ────────────────────────────────────────────────────────────
(function initTheme() {
    const saved = localStorage.getItem('bg-theme');
    if (saved === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    }
})();

document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('themeToggle');
    if (!btn) return;

    btn.addEventListener('click', function () {
        const root = document.documentElement;
        const isDark = root.getAttribute('data-theme') === 'dark';
        if (isDark) {
            root.removeAttribute('data-theme');
            localStorage.setItem('bg-theme', 'light');
        } else {
            root.setAttribute('data-theme', 'dark');
            localStorage.setItem('bg-theme', 'dark');
        }
    });
});

console.log('BrightGuard - Main script loaded');
