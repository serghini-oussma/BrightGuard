"""
Script de génération automatique des annotations YOLO
Crée les fichiers .txt pour chaque image basé sur le nom du fichier

Classes (par nom):
- solar-panel → classe 0
- Tv → classe 1
- Window → classe 2
- mirror → classe 3

Usage:
    python generate_yolo_annotations.py
"""

import os
from pathlib import Path

# Chemins
IMAGES_PATH = 'yolo_data/images/'
LABELS_PATH = 'yolo_data/labels/'

# Mapping classe → ID
CLASS_MAP = {
    'solar-panel': 0,
    'tv': 1,
    'window': 2,
    'mirror': 3
}

print("=" * 60)
print("🚀 GÉNÉRATION DES ANNOTATIONS YOLO")
print("=" * 60)

# Créer le dossier labels s'il n'existe pas
os.makedirs(LABELS_PATH, exist_ok=True)
print(f"\n📂 Dossier labels créé: {LABELS_PATH}")

# Lister toutes les images
image_files = os.listdir(IMAGES_PATH)
image_files = [f for f in image_files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]

print(f"\n📊 Nombre d'images trouvées: {len(image_files)}")

# Compter par classe
class_counts = {class_name: 0 for class_name in CLASS_MAP.keys()}

# Générer les annotations
print(f"\n🔧 Génération des annotations...")
print("=" * 60)

generated_count = 0
error_count = 0

for image_file in image_files:
    # Déterminer la classe par le nom du fichier
    filename_lower = image_file.lower()
    class_id = None
    class_name = None
    
    for class_key, class_id_num in CLASS_MAP.items():
        if class_key in filename_lower:
            class_id = class_id_num
            class_name = class_key
            break
    
    if class_id is None:
        print(f"  ❌ {image_file}: CLASSE NON RECONNUE!")
        error_count += 1
        continue
    
    # Créer le fichier .txt
    image_name = os.path.splitext(image_file)[0]
    txt_file = os.path.join(LABELS_PATH, f'{image_name}.txt')
    
    # Écrire l'annotation (format YOLO simple)
    # Format: class_id center_x center_y width height
    # Valeurs normalisées entre 0 et 1
    # Ici on utilise des valeurs par défaut (objet au centre, assez grand)
    with open(txt_file, 'w') as f:
        f.write(f'{class_id} 0.5 0.5 0.8 0.8\n')
    
    class_counts[class_name] += 1
    generated_count += 1
    
    if generated_count % 500 == 0:
        print(f"  ✅ {generated_count} annotations générées...")

print("=" * 60)
print(f"\n✅ ANNOTATIONS GÉNÉRÉES AVEC SUCCÈS!")

# Afficher les statistiques
print(f"\n📊 Résumé:")
print(f"  Annotations générées: {generated_count}")
print(f"  Erreurs: {error_count}")

print(f"\n📈 Répartition par classe:")
for class_name, count in class_counts.items():
    class_id = CLASS_MAP[class_name]
    print(f"  [{class_id}] {class_name}: {count} annotations")

# Vérifier que chaque image a un .txt
print(f"\n🔍 Vérification...")
images_with_labels = 0
for image_file in image_files:
    image_name = os.path.splitext(image_file)[0]
    txt_file = os.path.join(LABELS_PATH, f'{image_name}.txt')
    if os.path.exists(txt_file):
        images_with_labels += 1

print(f"  Images avec annotations: {images_with_labels}/{len(image_files)}")

if images_with_labels == len(image_files):
    print(f"  ✅ TOUTES LES IMAGES ONT LEURS ANNOTATIONS!")
else:
    print(f"  ⚠️  Attention: {len(image_files) - images_with_labels} images sans annotation")

print(f"\n" + "=" * 60)
print(f"🎉 FINI!")
print(f"=" * 60)

print(f"\n📝 Exemple de fichier annotation:")
print(f"  Fichier image: solar-panel (1).jpg")
print(f"  Fichier annotation: solar-panel (1).txt")
print(f"  Contenu du .txt: 0 0.5 0.5 0.8 0.8")
print(f"\n  Signification:")
print(f"    0 = classe solar-panel")
print(f"    0.5 = position X du centre (50%)")
print(f"    0.5 = position Y du centre (50%)")
print(f"    0.8 = largeur de la boîte (80%)")
print(f"    0.8 = hauteur de la boîte (80%)")

print(f"\n📂 Tous les fichiers .txt sont dans: {LABELS_PATH}")
