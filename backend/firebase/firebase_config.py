"""
Configuration Firebase avec Firebase Admin SDK
"""

import os
import logging
import firebase_admin
from firebase_admin import credentials, firestore

logger = logging.getLogger(__name__)

_db = None

# Chemins
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_KEY = os.path.join(BASE_DIR, 'serviceAccountKey.json')


def initialize_firebase():
    """Initialiser Firebase si la clé de compte de service existe"""
    global _db
    
    if not os.path.exists(SERVICE_ACCOUNT_KEY):
        logger.warning(f"Clé de compte Firebase non trouvée: {SERVICE_ACCOUNT_KEY}")
        logger.warning("Firebase Firestore ne sera pas disponible. L'application fonctionnera sans.")
        return False
    
    try:
        # Initialiser Firebase Admin SDK
        cred = credentials.Certificate(SERVICE_ACCOUNT_KEY)
        
        # Vérifier si Firebase est déjà initialisé
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)
            logger.info("Firebase Admin SDK initialisé")
        
        # Obtenir l'instance Firestore
        _db = firestore.client()
        logger.info("Firestore client obtenu avec succès")
        
        return True
    
    except Exception as e:
        logger.error(f"Erreur initialisation Firebase: {str(e)}")
        return False


def get_firestore_db():
    """
    Obtenir le client Firestore
    
    Returns:
        Client Firestore ou None
    """
    global _db
    
    if _db is None:
        if not initialize_firebase():
            logger.warning("Firebase non disponible")
            return None
    
    return _db
