"""
Pipeline ML pour la détection et classification des panneaux solaires
YOLO pour la détection → CNN pour la classification de l'état
"""

import os
import numpy as np
import cv2
import logging
from pathlib import Path
from PIL import Image

logger = logging.getLogger(__name__)

# Chemins des modèles
BASE_DIR = Path(__file__).resolve().parent.parent
YOLO_MODEL_PATH = BASE_DIR.parent / 'YOLO' / 'yolo_panneau.pt'
CNN_MODEL_PATH = BASE_DIR.parent / 'CNN' / 'cnn_state_rebuilt.h5'

# Variables globales pour charger les modèles UNE SEULE FOIS
_yolo_model = None
_cnn_model = None

# Mapping des classes CNN (6 classes, ordre alphabétique du dossier d'entraînement)
CNN_CLASSES = {
    0: 'bird_drop',
    1: 'clean',
    2: 'dusty',
    3: 'electrical_damage',
    4: 'physical_damage',
    5: 'snow_covered'
}

# Mapping des classes YOLO
YOLO_CLASSES = {
    0: 'panneau',
    1: 'tv',
    2: 'fenetre',
    3: 'miroir',
    4: 'autre'
}


def load_yolo_model():
    """Charger le modèle YOLO une seule fois"""
    global _yolo_model
    if _yolo_model is None:
        try:
            import torch
            from ultralytics import YOLO
            logger.info(f"Chargement du modèle YOLO depuis {YOLO_MODEL_PATH}")
            
            # Patch torch.load pour désactiver weights_only (source de confiance)
            _original_torch_load = torch.load
            
            def patched_torch_load(*args, **kwargs):
                kwargs['weights_only'] = False
                return _original_torch_load(*args, **kwargs)
            
            torch.load = patched_torch_load
            
            try:
                _yolo_model = YOLO(str(YOLO_MODEL_PATH))
            finally:
                # Restaurer torch.load original
                torch.load = _original_torch_load
            
            logger.info("Modèle YOLO chargé avec succès")
        except ImportError:
            logger.error("ultralytics n'est pas installé. Installez avec: pip install ultralytics")
            raise
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle YOLO: {str(e)}")
            raise
    return _yolo_model


def load_cnn_model():
    """Charger le modèle CNN une seule fois"""
    global _cnn_model
    if _cnn_model is None:
        try:
            import tensorflow as tf
            logger.info(f"Chargement du modèle CNN depuis {CNN_MODEL_PATH}")
            _cnn_model = tf.keras.models.load_model(str(CNN_MODEL_PATH))
            logger.info(f"Modèle CNN chargé avec succès. Input shape: {_cnn_model.input_shape}")
        except ImportError:
            logger.error("tensorflow n'est pas installé. Installez avec: pip install tensorflow")
            raise
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle CNN: {str(e)}")
            raise
    return _cnn_model


def detect_solar_panel_yolo(image_path):
    """
    Détecte les panneaux solaires avec YOLO
    
    Args:
        image_path: Chemin vers l'image
    
    Returns:
        Dict avec success (bool), detected (bool), bbox (tuple), confidence (float)
    """
    try:
        yolo = load_yolo_model()
        
        # Run inference
        results = yolo(str(image_path), conf=0.5)
        
        # Vérifier les détections
        for r in results:
            boxes = r.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                
                # Si c'est un panneau (classe 0)
                if class_id == 0:
                    bbox = box.xyxy[0].cpu().numpy()  # [x1, y1, x2, y2]
                    logger.info(f"Panneau détecté avec confiance: {confidence:.2%}")
                    return {
                        "success": True,
                        "detected": True,
                        "bbox": bbox,
                        "confidence": confidence
                    }
        
        # Aucun panneau détecté
        logger.warning("Aucun panneau solaire détecté")
        return {
            "success": True,
            "detected": False,
            "error": "Aucun panneau solaire détecté dans cette image"
        }
    
    except Exception as e:
        logger.error(f"Erreur YOLO: {str(e)}", exc_info=True)
        return {
            "success": False,
            "error": f"Erreur détection: {str(e)}"
        }


def classify_panel_state_cnn(image_path, bbox=None):
    """Classifie l'état du panneau avec CNN (input 224x224x3)"""
    try:
        cnn = load_cnn_model()

        # Charger l'image
        if bbox is not None:
            image = cv2.imread(str(image_path))
            if image is None:
                raise ValueError(f"Impossible de charger l'image: {image_path}")
            x1, y1, x2, y2 = [int(v) for v in bbox]
            panel_image = image[y1:y2, x1:x2]
            panel_image = cv2.resize(panel_image, (224, 224))
            panel_image = cv2.cvtColor(panel_image, cv2.COLOR_BGR2RGB)
        else:
            image = Image.open(str(image_path)).convert('RGB')
            panel_image = np.array(image.resize((224, 224)))

        # Prétraitement ResNet50 (même pipeline que l'entraînement)
        import tensorflow as tf
        panel_image = panel_image.astype('float32')
        batch_image = np.expand_dims(panel_image, axis=0)  # (1, 224, 224, 3)
        batch_image = tf.keras.applications.resnet50.preprocess_input(batch_image)
        logger.info(f"Batch CNN shape: {batch_image.shape}")

        # Prédiction
        predictions = cnn.predict(batch_image, verbose=0)
        logger.info(f"Prédictions raw: {predictions}")

        # Aplatir
        preds = np.array(predictions).flatten()
        logger.info(f"Prédictions flatten: {preds}")

        class_id = int(np.argmax(preds))
        confidence = float(preds[class_id])
        class_name = CNN_CLASSES.get(class_id, 'unknown')

        logger.info(f"État: {class_name} ({confidence:.2%})")

        return {
            "success": True,
            "class_id": class_id,
            "class_name": class_name,
            "confidence": confidence
        }

    except Exception as e:
        logger.error(f"Erreur CNN: {str(e)}", exc_info=True)
        return {
            "success": False,
            "error": f"Erreur classification: {str(e)}"
        }


def predict_solar_panel(image_path):
    """
    Pipeline complet: YOLO → CNN
    
    Args:
        image_path: Chemin vers l'image
    
    Returns:
        Dict avec résultat complet ou erreur
    """
    try:
        from utils.recommendations import get_recommendation
        
        logger.info(f"Début de l'analyse: {image_path}")
        
        # Étape 1: YOLO - Détection du panneau
        yolo_result = detect_solar_panel_yolo(image_path)
        
        if not yolo_result["success"]:
            logger.error(f"Erreur YOLO: {yolo_result.get('error')}")
            return {"success": False, "error": yolo_result.get('error', 'Erreur détection')}
        
        if not yolo_result["detected"]:
            logger.warning("Aucun panneau détecté")
            return {"success": False, "error": yolo_result["error"]}
        
        # Étape 2: CNN - Classification de l'état
        bbox = yolo_result.get("bbox")
        cnn_result = classify_panel_state_cnn(image_path, bbox)
        
        if not cnn_result["success"]:
            logger.error(f"Erreur CNN: {cnn_result.get('error')}")
            return {"success": False, "error": cnn_result.get('error', 'Erreur classification')}
        
        # Étape 3: Recommandations
        etat = cnn_result["class_name"]
        recommendations = get_recommendation(etat)
        
        result = {
            "success": True,
            "etat": etat,
            "confiance": round(cnn_result["confidence"] * 100, 1),
            "cout": recommendations["cout"],
            "perte_energie": recommendations["perte_energie"],
            "urgence": recommendations["urgence"],
            "conseil": recommendations["conseil"]
        }
        
        logger.info(f"Analyse complétée: {result}")
        return result
    
    except Exception as e:
        logger.error(f"Erreur pipeline: {str(e)}", exc_info=True)
        return {"success": False, "error": f"Erreur serveur: {str(e)}"}
