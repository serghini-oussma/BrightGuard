/**
 * Script pour la page de résultats et l'upload
 */

/**
 * Configuration page d'upload
 */
function setupUploadPage() {
    const uploadZone = document.getElementById('uploadZone');
    const uploadButton = document.getElementById('uploadButton');
    const fileInput = document.getElementById('fileInput');
    const analyzeButton = document.getElementById('analyzeButton');
    const previewContainer = document.getElementById('previewContainer');
    const previewImage = document.getElementById('previewImage');
    const previewFileName = document.getElementById('previewFileName');
    const previewFileSize = document.getElementById('previewFileSize');
    
    let selectedFile = null;

    // Clic sur la zone de drop
    uploadZone.addEventListener('click', () => fileInput.click());

    // Clic sur le bouton
    uploadButton.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    // Drag & drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // Sélection de fichier
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    // Fonction pour traiter la sélection de fichier
    function handleFileSelect(file) {
        hideError();
        
        // Valider le fichier
        const validation = validateImageFile(file);
        if (!validation.valid) {
            showError(validation.error);
            return;
        }

        selectedFile = file;

        // Afficher l'aperçu
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            previewFileName.textContent = file.name;
            previewFileSize.textContent = formatFileSize(file.size);
            previewContainer.style.display = 'flex';
            analyzeButton.style.display = 'flex';
        };
        reader.readAsDataURL(file);
    }

    // Bouton Analyser
    analyzeButton.addEventListener('click', async () => {
        if (!selectedFile) {
            showError('Veuillez sélectionner une image');
            return;
        }

        await analyzeImage(selectedFile);
    });
}

/**
 * Analyser l'image
 */
async function analyzeImage(file) {
    const loaderContainer = document.getElementById('loaderContainer');
    const analyzeButton = document.getElementById('analyzeButton');
    const analyzeButtonText = document.getElementById('analyzeButtonText');
    const analyzeLoader = document.getElementById('analyzeLoader');

    try {
        // Afficher le loader
        loaderContainer.style.display = 'flex';
        analyzeButton.disabled = true;
        analyzeButtonText.style.display = 'none';
        analyzeLoader.style.display = 'block';

        // Créer FormData
        const formData = new FormData();
        formData.append('photo', file);

        // Envoyer requête
        const response = await fetch(PREDICT_ENDPOINT, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCsrfToken()
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Erreur lors de l\'analyse');
        }

        if (!data.success) {
            // Erreur YOLO
            showError(data.error);
            loaderContainer.style.display = 'none';
            analyzeButton.disabled = false;
            analyzeButtonText.style.display = 'inline';
            analyzeLoader.style.display = 'none';
            return;
        }

        // Sauvegarder les résultats en session
        saveResultsToSession(data);

        // Rediriger vers la page résultats
        goToResults();

    } catch (error) {
        console.error('Erreur:', error);
        showError(error.message || 'Erreur serveur. Veuillez réessayer.');
        loaderContainer.style.display = 'none';
        analyzeButton.disabled = false;
        analyzeButtonText.style.display = 'inline';
        analyzeLoader.style.display = 'none';
    }
}

/**
 * Configuration page de résultats
 */
function setupResultsPage() {
    // Vérifier si un ID est passé en paramètre d'URL (depuis l'historique)
    const urlParams = new URLSearchParams(window.location.search);
    const analysisId = urlParams.get('id');

    if (analysisId) {
        // Afficher le bouton retour
        const backBtn = document.getElementById('backBtnWrapper');
        if (backBtn) backBtn.style.display = 'block';

        // Chargement depuis l'historique : récupérer depuis l'API
        loadResultsFromAPI(analysisId);
        return;
    }

    // Récupérer les résultats depuis la session (après une nouvelle analyse)
    const results = getResultsFromSession();

    if (!results) {
        // Pas de résultats, rediriger vers l'accueil
        window.location.href = '/';
        return;
    }

    // Afficher les résultats
    displayResults(results);

    // Bouton Export PDF
    const exportButton = document.getElementById('exportPDFButton');
    if (exportButton) {
        exportButton.addEventListener('click', () => exportToPDF(results.firebase_id));
    }
}

/**
 * Charger les résultats depuis l'API (pour l'historique)
 */
async function loadResultsFromAPI(analysisId) {
    const API_URL = `/api/analysis/${analysisId}/`;
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            let errMsg = 'Analyse non trouvée (code ' + response.status + ')';
            try { const e = await response.json(); errMsg = e.error || errMsg; } catch(_) {}
            throw new Error(errMsg);
        }

        const data = await response.json();
        if (!data.success) {
            throw new Error(data.error || 'Erreur lors du chargement');
        }

        // Afficher les résultats
        displayResults(data);

        // Bouton Export PDF
        const exportButton = document.getElementById('exportPDFButton');
        if (exportButton) {
            exportButton.addEventListener('click', () => exportToPDF(data.firebase_id));
        }
    } catch (error) {
        console.error('Erreur chargement analyse:', error);
        // Afficher l'erreur dans le modal au lieu de rediriger silencieusement
        const errorModal = document.getElementById('errorModal');
        const errorModalText = document.getElementById('errorModalText');
        if (errorModal && errorModalText) {
            errorModalText.textContent = 'Impossible de charger l\'analyse : ' + error.message;
            errorModal.style.display = 'flex';
        } else {
            alert('Erreur : ' + error.message);
        }
    }
}

/**
 * Afficher les résultats
 */
function displayResults(data) {
    // Photo
    const photoElement = document.getElementById('resultPhoto');
    if (photoElement && data.photo_path) {
        photoElement.src = data.photo_path;
    }

    // Badge état
    const badgeEtat = document.getElementById('badgeEtat');
    if (badgeEtat) {
        const etat = data.etat.toLowerCase();
        badgeEtat.textContent = etat.replace('_', ' ').toUpperCase();
        badgeEtat.className = `badge ${etat}`;
    }

    // Valeurs
    document.getElementById('etatValue').textContent = 
        data.etat.replace('_', ' ').charAt(0).toUpperCase() + 
        data.etat.replace('_', ' ').slice(1);
    
    document.getElementById('confianceValue').textContent = 
        (typeof data.confiance === 'number' ? data.confiance.toFixed(1) : data.confiance) + '%';
    
    document.getElementById('coutValue').textContent = 
        (data.cout_reparation !== undefined ? data.cout_reparation : data.cout) + ' €';
    
    document.getElementById('perteValue').textContent = 
        (data.perte_energie !== undefined ? data.perte_energie : data.perte) + '%';

    // Urgence
    const urgenceValue = data.urgence || data.urgence;
    const urgenceBadge = document.getElementById('urgenceBadge');
    if (urgenceBadge) {
        urgenceBadge.textContent = urgenceValue.toUpperCase();
        urgenceBadge.className = `urgence-badge ${urgenceValue.toLowerCase()}`;
    }

    // Conseil
    document.getElementById('adviceText').textContent = data.conseil;
}

/**
 * Exporter en PDF
 */
async function exportToPDF(firebaseId) {
    const exportButton = document.getElementById('exportPDFButton');
    const loadingMessage = document.getElementById('loadingMessage');
    const errorMessage = document.getElementById('errorMessage');

    try {
        // Afficher le loader
        exportButton.disabled = true;
        loadingMessage.style.display = 'flex';
        errorMessage.style.display = 'none';

        // Envoyer requête
        const response = await fetch(EXPORT_ENDPOINT, {
            method: 'POST',
            body: JSON.stringify({ firebase_id: firebaseId }),
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            }
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Erreur lors de la génération du PDF');
        }

        // Télécharger le PDF
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `rapport_brightguard_${firebaseId}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

    } catch (error) {
        console.error('Erreur:', error);
        const errorMessageText = document.getElementById('errorMessageText');
        errorMessageText.textContent = error.message || 'Erreur lors de l\'export PDF';
        errorMessage.style.display = 'block';
    } finally {
        exportButton.disabled = false;
        loadingMessage.style.display = 'none';
    }
}

/**
 * Fermer le modal d'erreur
 */
function closeErrorModal() {
    const errorModal = document.getElementById('errorModal');
    if (errorModal) {
        errorModal.style.display = 'none';
    }
}

console.log('BrightGuard - Results script loaded');
