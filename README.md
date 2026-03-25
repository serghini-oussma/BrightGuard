# BrightGuard - Système d'Analyse de Panneaux Solaires

Application Django + IA pour analyser l'état des panneaux solaires via des modèles ML (YOLO + CNN).

## 📋 Architecture

```
BRIGHTGUARD/
├── CNN/
│   ├── cnn_state.h5              ← Modèle CNN TensorFlow (5 classes)
│   └── CNN_Train.ipynb
├── YOLO/
│   ├── yolo_panneau.pt           ← Modèle YOLO ultralytics
│   └── yolo_data/
└── backend/                      ← Projet Django
    ├── manage.py
    ├── BrightGuard_project/      ← Config Django
    ├── api/                      ← API REST endpoints
    ├── dashboard/                ← Frontend (templates + static)
    ├── utils/                    ← Pipeline ML + Firebase + PDF
    ├── firebase/                 ← Config Firebase
    ├── media/                    ← Photos uploadées
    └── static/                   ← CSS, JS
```

## 🚀 Installation & Setup

### 1. Prérequis
- Python 3.9+
- Virtual Environment (venv)
- Firebase Admin SDK (optional pour développement)

### 2. Cloner et installer

```bash
cd BrightGuard/backend

# Créer l'environnement virtuel
python -m venv venv
source venv/Scripts/activate    # Windows
# ou source venv/bin/activate   # Linux/Mac

# Installer les dépendances
pip install -r ../requirements.txt
```

### 3. Configurer Django

```bash
# Migrations (optionnel - pas de DB pour les analyses)
python manage.py migrate

# Créer un super utilisateur (optionnel)
python manage.py createsuperuser
```

### 4. Configuration Firebase (optionnel)

Pour activer Firestore:
1. Télécharger la clé de compte (`serviceAccountKey.json`)
2. La placer dans `backend/firebase/serviceAccountKey.json`

Sans cette clé, l'application fonctionnera en mode dégradé (pas de persistance Firebase).

### 5. Lancer le serveur

```bash
# Développement
python manage.py runserver

# Accéder à: http://localhost:8000
```

## 📡 API Endpoints

### 1. POST `/api/predict/`
Analyser une photo de panneau solaire.

**Request:**
```bash
curl -X POST http://localhost:8000/api/predict/ \
  -F "photo=@panel.jpg"
```

**Response (201 OK):**
```json
{
  "success": true,
  "etat": "dusty",
  "confiance": 92.5,
  "cout_reparation": 50,
  "perte_energie": 15,
  "urgence": "moyenne",
  "conseil": "Nettoyer le panneau avec un chiffon doux",
  "firebase_id": "abc123xyz",
  "photo_path": "/media/uploads/photo_abc123.jpg"
}
```

**Response (erreur YOLO):**
```json
{
  "success": false,
  "error": "Aucun panneau solaire détecté dans cette image"
}
```

### 2. POST `/api/export/`
Exporter les résultats en PDF.

**Request:**
```bash
curl -X POST http://localhost:8000/api/export/ \
  -H "Content-Type: application/json" \
  -d '{"firebase_id": "abc123xyz"}'
```

**Response:** PDF file (rapport_brightguard_abc123xyz.pdf)

## 🎨 Pages Frontend

### 1. Index (`/`)
- Drag & drop pour upload
- Aperçu de l'image
- Bouton "Analyser"
- Messages d'erreur YOLO

### 2. Résultats (`/results/`)
- Photo du panneau
- Tableau des résultats
- Conseil d'action
- Bouton "Exporter PDF"

## 🤖 Pipeline ML

### Étape 1: YOLO (Détection)
- Détecte les panneaux solaires dans l'image
- Classe: `panneau` (indice 0)
- Rejette: `tv`, `fenetre`, `miroir`, `autre`

### Étape 2: CNN (Classification de l'état)
- Classifie l'état du panneau détecté
- 5 classes:
  - `bon` (Index 0)
  - `dusty` (Index 1)
  - `electrical_damage` (Index 2)
  - `physical_damage` (Index 3)
  - `snow_covered` (Index 4)

### Lookup Table (Recommandations)
| État | Coût | Perte | Urgence | Conseil |
|------|------|-------|---------|---------|
| bon | 0€ | 0% | basse | Aucune action |
| dusty | 50€ | 15% | moyenne | Nettoyer |
| electrical_damage | 200€ | 60% | haute | Électricien |
| physical_damage | 400€ | 80% | critique | Remplacement |
| snow_covered | 10€ | 100% | moyenne | Déneiger |

## 📁 Stockage

### Photos (Local)
- Stockées dans: `backend/media/uploads/`
- Format: `photo_{uuid}.jpg`
- Servies via: `/media/uploads/`

### Données (Firebase)
- Collection: `analyses`
- Document ID = `firebase_id`
- Champs: date, photo_path, etat, confiance, cout, perte_energie, urgence, conseil

## 🛠️ Configuration

### settings.py
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
STATIC_URL = '/static/'
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Casablanca'
```

### Chemins ML
```python
YOLO_MODEL_PATH = BASE_DIR.parent.parent / 'YOLO' / 'yolo_panneau.pt'
CNN_MODEL_PATH = BASE_DIR.parent.parent / 'CNN' / 'cnn_state.h5'
```

## 📦 Dépendances Clés

- **Django 4.2.9** - Framework web
- **DRF 3.14.0** - API REST
- **ultralytics** - YOLO v8
- **TensorFlow 2.15+** - CNN (Keras)
- **firebase-admin** - Firestore
- **ReportLab 4.1.0** - Génération PDF
- **Pillow** - Traitement d'images
- **OpenCV** - Vision par ordinateur

## ✅ Checklist Déploiement

- [ ] `serviceAccountKey.json` placé dans `backend/firebase/`
- [ ] `logoBG.png` placé dans `backend/dashboard/static/images/`
- [ ] Dossiers `media/` créés (auto-création)
- [ ] Modèles YOLO et CNN présents
- [ ] `requirements.txt` installés
- [ ] `python manage.py migrate` exécuté
- [ ] Tester endpoints API
- [ ] Frontend responsive

## 🐛 Troubleshooting

### ModuleNotFoundError: No module named 'api'
```bash
python manage.py startapp api
python manage.py startapp dashboard
```

### YOLO/CNN non trouvés
Vérifier les chemins:
```bash
ls ../../YOLO/yolo_panneau.pt
ls ../../CNN/cnn_state.h5
```

### Firebase non initialisé
- Vérifier `firebase/serviceAccountKey.json` existe
- Vérifier permissions Firebase
- L'app fonctionne sans Firebase (mode dégradé)

### Port 8000 déjà utilisé
```bash
python manage.py runserver 8001
```

## 📝 Notes Développement

- **Chargement ML**: YOLO et CNN sont chargés UNE SEULE FOIS au démarrage
- **Session Storage**: Les résultats passent par sessionStorage (pas de cookies)
- **Pas de DB SQL**: Les analyses sont dans Firebase uniquement
- **CORS**: Tous les origins autorisés (à restreindre en prod)
- **Frontend Native**: fetch() JS natif, pas jQuery

## 📞 Support

Pour plus d'informations:
- Documentation Django: https://docs.djangoproject.com/
- YOLO: https://docs.ultralytics.com/
- Firebase Admin: https://firebase.google.com/docs/admin/setup
- ReportLab: https://www.reportlab.com/docs/reportlab-userguide.pdf

---

**BrightGuard v1.0** | EST Oujda 2026
