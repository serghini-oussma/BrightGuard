import os
import uuid
from datetime import datetime
from django.conf import settings
from django.http import FileResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import PredictSerializer, ExportPDFSerializer
from utils.ml_pipeline import predict_solar_panel
from utils.firebase_handler import save_analysis_to_firebase, get_analysis_from_firebase
from utils.pdf_generator import generate_pdf_report
import logging

logger = logging.getLogger(__name__)


@api_view(['POST'])
def predict_view(request):
    """
    Endpoint pour analyser une photo de panneau solaire
    
    POST /api/predict/
    Content-Type: multipart/form-data
    Body: { "photo": <file> }
    
    Retourne:
    {
        "success": true/false,
        "etat": "...",
        "confiance": ...,
        "cout_reparation": ...,
        "perte_energie": ...,
        "urgence": "...",
        "conseil": "...",
        "firebase_id": "...",
        "photo_path": "..."
    }
    """
    try:
        # Valider le serializer
        serializer = PredictSerializer(data=request.FILES)
        if not serializer.is_valid():
            return Response(
                {"success": False, "error": "Image invalide", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        photo_file = serializer.validated_data['photo']

        # Générer un ID unique et sauvegarder l'image
        # Conserver l'extension originale pour ne pas altérer la qualité
        unique_id = str(uuid.uuid4())[:12]
        original_name = photo_file.name or "photo.jpg"
        ext = os.path.splitext(original_name)[1].lower() or ".jpg"
        photo_filename = f"photo_{unique_id}{ext}"
        photo_path_relative = f"uploads/{photo_filename}"
        photo_full_path = settings.MEDIA_ROOT / photo_path_relative

        # Créer le répertoire uploads s'il n'existe pas
        os.makedirs(settings.MEDIA_ROOT / 'uploads', exist_ok=True)

        # Sauvegarder l'image (seek(0) au cas où PIL/DRF a avancé le curseur lors de la validation)
        photo_file.seek(0)
        with open(photo_full_path, 'wb') as destination:
            for chunk in photo_file.chunks():
                destination.write(chunk)

        # Normaliser vers JPEG pour garantir la compatibilité avec cv2 / ML pipeline
        # (WebP, AVIF, BMP, TIFF, GIF, HEIC → JPEG RGB)
        try:
            from PIL import Image as _PILImage
            with _PILImage.open(photo_full_path) as _img:
                _img_rgb = _img.convert('RGB')
                jpeg_filename = f"photo_{unique_id}.jpg"
                photo_path_relative = f"uploads/{jpeg_filename}"
                photo_full_path = settings.MEDIA_ROOT / photo_path_relative
                _img_rgb.save(photo_full_path, 'JPEG', quality=92)
            # Supprimer l'original si l'extension était différente
            original_path = settings.MEDIA_ROOT / f"uploads/{photo_filename}"
            if original_path != photo_full_path and original_path.exists():
                original_path.unlink()
        except Exception as _e:
            logger.warning(f"Normalisation JPEG échouée, on garde l'original: {_e}")

        logger.info(f"Photo sauvegardée: {photo_full_path}")

        # Exécuter le pipeline ML
        result = predict_solar_panel(str(photo_full_path))

        if not result["success"]:
            # Erreur YOLO: aucun panneau détecté
            return Response(result, status=status.HTTP_200_OK)

        # Préparer les résultats
        firebase_id = unique_id
        analysis_result = {
            "success": True,
            "etat": result["etat"],
            "confiance": result["confiance"],
            "cout_reparation": result["cout"],
            "perte_energie": result["perte_energie"],
            "urgence": result["urgence"],
            "conseil": result["conseil"],
            "firebase_id": firebase_id,
            "photo_path": f"/media/{photo_path_relative}"
        }

        # Sauvegarder dans Firebase
        if getattr(request.user, "is_authenticated", False):
            user_email = request.user.email
            full_name = f"{request.user.first_name} {request.user.last_name}".strip()
        else:
            user_email = ""
            full_name = ""
        firebase_data = {
            "date": datetime.now().isoformat(),
            "photo_path": photo_path_relative,
            "etat": result["etat"],
            "confiance": result["confiance"],
            "cout": result["cout"],
            "perte_energie": result["perte_energie"],
            "urgence": result["urgence"],
            "conseil": result["conseil"],
            "user_email": user_email,
            "user_full_name": full_name
        }
        save_analysis_to_firebase(firebase_id, firebase_data)

        logger.info(f"Analyse complétée: {firebase_id}")
        return Response(analysis_result, status=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Erreur lors de l'analyse: {str(e)}", exc_info=True)
        return Response(
            {"success": False, "error": f"Erreur serveur: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def export_pdf_view(request):
    """
    Endpoint pour exporter les résultats en PDF
    
    POST /api/export/
    Content-Type: application/json
    Body: { "firebase_id": "..." }
    
    Retourne: PDF file
    """
    try:
        # Valider le serializer
        serializer = ExportPDFSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"success": False, "error": "Données invalides", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        firebase_id = serializer.validated_data['firebase_id']

        # Récupérer les données depuis Firebase
        analysis_data = get_analysis_from_firebase(firebase_id)
        if not analysis_data:
            return Response(
                {"success": False, "error": "Analyse non trouvée"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Générer le PDF
        pdf_buffer = generate_pdf_report(firebase_id, analysis_data)

        # Retourner le PDF
        pdf_buffer.seek(0)
        response = FileResponse(pdf_buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="rapport_brightguard_{firebase_id}.pdf"'

        return response

    except Exception as e:
        logger.error(f"Erreur lors de l'export PDF: {str(e)}", exc_info=True)
        return Response(
            {"success": False, "error": f"Erreur serveur: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_analysis_view(request, analysis_id):
    """
    Endpoint pour récupérer une analyse par ID

    GET /api/analysis/<analysis_id>/

    Retourne les données complètes de l'analyse
    """
    try:
        analysis_data = get_analysis_from_firebase(analysis_id)
        if not analysis_data:
            return Response(
                {"success": False, "error": "Analyse non trouvée"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "success": True,
            "firebase_id": analysis_id,
            "etat": analysis_data.get("etat", ""),
            "confiance": analysis_data.get("confiance", 0),
            "cout_reparation": analysis_data.get("cout", 0),
            "perte_energie": analysis_data.get("perte_energie", 0),
            "urgence": analysis_data.get("urgence", ""),
            "conseil": analysis_data.get("conseil", ""),
            "photo_path": f"/media/{analysis_data.get('photo_path', '')}",
            "date": analysis_data.get("date", ""),
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Erreur lors de la récupération de l'analyse: {str(e)}", exc_info=True)
        return Response(
            {"success": False, "error": f"Erreur serveur: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
