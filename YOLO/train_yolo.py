from ultralytics import YOLO

# Charger le modèle pré-entraîné
print("=" * 50)
print("🚀 ENTRAÎNEMENT YOLO")
print("=" * 50)

print("\n📥 Chargement du modèle pré-entraîné...")
model = YOLO('yolov8n.pt')  # nano = plus rapide
print("✅ Modèle chargé!")

# Entraîner
print("\n🚀 Entraînement en cours...")
print("=" * 50)

results = model.train(
    data='./yolo_data/data.yaml',
    epochs=100,
    imgsz=640,
    device='cpu',
    patience=20,
    verbose=True
)

print("=" * 50)
print("✅ Entraînement terminé!")

# Sauvegarder
print(f"\n💾 Sauvegarde du modèle...")
model.save('./models/yolo_panneau.pt')
print("✅ Modèle sauvegardé: ../models/yolo_panneau.pt")

print("\n" + "=" * 50)
print("🎉 FINI!")
print("=" * 50)