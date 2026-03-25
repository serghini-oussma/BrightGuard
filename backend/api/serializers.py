from rest_framework import serializers


class PredictSerializer(serializers.Serializer):
    """Serializer pour la prédiction de l'état du panneau solaire"""
    photo = serializers.ImageField(required=True)

    def validate_photo(self, value):
        """Valider l'image uploadée"""
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise serializers.ValidationError("La taille de l'image ne doit pas dépasser 10MB")
        return value


class ExportPDFSerializer(serializers.Serializer):
    """Serializer pour l'export PDF"""
    firebase_id = serializers.CharField(required=True)
