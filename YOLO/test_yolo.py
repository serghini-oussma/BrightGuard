from ultralytics import YOLO

# Charger le modèle
model = YOLO('./models/yolo_panneau.pt')

# Tester sur une image
test_image = './solar.jpeg'

print(" Prédiction en cours...")
results = model.predict(test_image, conf=0.5)

print("\nRésultats:")
for result in results:
    print(f"  Image: {result.path}")
    print(f"  Objets détectés: {len(result.boxes)}")
    
    for box in result.boxes:
        class_id = int(box.cls[0])
        class_name = result.names[class_id]
        confidence = box.conf[0]
        
        print(f"\n  ✅ Classe: {class_name}")
        print(f"  Confiance: {confidence*100:.2f}%")