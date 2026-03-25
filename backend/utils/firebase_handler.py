"""
Gestionnaire Firebase Firestore pour stocker et récupérer les analyses
"""

import logging
from firebase.firebase_config import get_firestore_db

logger = logging.getLogger(__name__)

COLLECTION_NAME = "analyses"


def save_analysis_to_firebase(analysis_id, data):
    """
    Sauvegarder une analyse dans Firestore
    
    Args:
        analysis_id: ID de l'analyse
        data: Dict contenant les données de l'analyse
    """
    try:
        db = get_firestore_db()
        
        # Sauvegarder dans la collection "analyses"
        db.collection(COLLECTION_NAME).document(analysis_id).set(data)
        logger.info(f"Analyse sauvegardée dans Firebase: {analysis_id}")
        
        return True
    except Exception as e:
        logger.error(f"Erreur sauvegarde Firebase: {str(e)}", exc_info=True)
        return False


def get_analysis_from_firebase(analysis_id):
    """
    Récupérer une analyse depuis Firestore
    
    Args:
        analysis_id: ID de l'analyse
    
    Returns:
        Dict avec les données ou None
    """
    try:
        db = get_firestore_db()
        
        doc = db.collection(COLLECTION_NAME).document(analysis_id).get()
        
        if doc.exists:
            logger.info(f"Analyse récupérée de Firebase: {analysis_id}")
            return doc.to_dict()
        else:
            logger.warning(f"Analyse non trouvée: {analysis_id}")
            return None
    
    except Exception as e:
        logger.error(f"Erreur récupération Firebase: {str(e)}", exc_info=True)
        return None


def get_all_analyses():
    """
    Récupérer toutes les analyses (pour des statistiques futures)
    
    Returns:
        Liste des documents
    """
    try:
        db = get_firestore_db()
        
        docs = db.collection(COLLECTION_NAME).stream()
        analyses = []
        
        for doc in docs:
            analyses.append({
                "id": doc.id,
                "data": doc.to_dict()
            })
        
        logger.info(f"Récupéré {len(analyses)} analyses de Firebase")
        return analyses
    
    except Exception as e:
        logger.error(f"Erreur récupération analyses: {str(e)}", exc_info=True)
        return []


def get_user_analyses(user_email):
    """
    Récupérer les analyses d'un utilisateur via son email

    Args:
        user_email: Email de l'utilisateur

    Returns:
        Liste des documents
    """
    if not user_email:
        return []
    try:
        db = get_firestore_db()

        docs = db.collection(COLLECTION_NAME).where("user_email", "==", user_email).stream()
        analyses = []

        for doc in docs:
            analyses.append({
                "id": doc.id,
                "data": doc.to_dict()
            })

        logger.info(f"Récupéré {len(analyses)} analyses pour {user_email}")
        return analyses

    except Exception as e:
        logger.error(f"Erreur récupération analyses utilisateur: {str(e)}", exc_info=True)
        return []
