// SafeEats Frontend Application
// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let selectedAllergens = new Set();
let uploadedFile = null;
let availableAllergens = [];

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    try {
        await loadAvailableAllergens();
    } catch (error) {
        console.error('Error initializing app:', error);
        showError('Failed to load allergen database. Please refresh the page.');
    }
}

// Load Available Allergens from API
async function loadAvailableAllergens() {
    try {
        const response = await fetch(`${API_BASE_URL}/allergens`);
        if (!response.ok) throw new Error('Failed to load allergens');

        availableAllergens = await response.json();
        renderAllergenList();
    } catch (error) {
        console.error('Error loading allergens:', error);
        // Fallback to default allergens if API fails
        availableAllergens = getDefaultAllergens();
        renderAllergenList();
    }
}

function getDefaultAllergens() {
    return [
        { id: 'milk', name: 'Milk', category: 'Dairy' },
        { id: 'eggs', name: 'Eggs', category: 'Eggs' },
        { id: 'fish', name: 'Fish', category: 'Fish' },
        { id: 'shellfish', name: 'Shellfish', category: 'Shellfish' },
        { id: 'tree_nuts', name: 'Tree Nuts', category: 'Tree Nuts' },
        { id: 'peanuts', name: 'Peanuts', category: 'Peanuts' },
        { id: 'wheat', name: 'Wheat', category: 'Wheat/Gluten' },
        { id: 'soy', name: 'Soy', category: 'Soy' },
        { id: 'sesame', name: 'Sesame', category: 'Sesame' }
    ];
}

// Render Allergen Selection Grid
function renderAllergenList() {
    const allergenList = document.getElementById('allergenList');
    allergenList.innerHTML = '';

    availableAllergens.forEach(allergen => {
        const chip = document.createElement('div');
        chip.className = 'allergen-chip';
        chip.dataset.allergenId = allergen.id;

        chip.innerHTML = `
            <input type="checkbox" id="allergen-${allergen.id}" value="${allergen.id}">
            <label for="allergen-${allergen.id}">${allergen.name}</label>
        `;

        chip.addEventListener('click', (e) => {
            if (e.target.tagName !== 'INPUT') {
                const checkbox = chip.querySelector('input');
                checkbox.checked = !checkbox.checked;
            }
            toggleAllergen(allergen.id, chip.querySelector('input').checked);
            chip.classList.toggle('selected');
        });

        allergenList.appendChild(chip);
    });
}

function toggleAllergen(allergenId, selected) {
    if (selected) {
        selectedAllergens.add(allergenId);
    } else {
        selectedAllergens.delete(allergenId);
    }
}

// Setup Event Listeners
function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', () => switchTab(button.dataset.tab));
    });

    // File upload
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    uploadArea.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) handleFileSelect(file);
    });

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            handleFileSelect(file);
        }
    });

    // Scan buttons
    document.getElementById('scanImageBtn').addEventListener('click', scanImage);
    document.getElementById('scanTextBtn').addEventListener('click', scanText);
}

// Tab Switching
function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.toggle('active', content.id === `${tabName}Tab`);
    });

    // Hide results when switching tabs
    document.getElementById('resultsSection').style.display = 'none';
}

// Handle File Selection
function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        showError('Please select an image file');
        return;
    }

    uploadedFile = file;

    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        const preview = document.getElementById('previewImage');
        const placeholder = document.querySelector('.upload-placeholder');

        preview.src = e.target.result;
        preview.style.display = 'block';
        placeholder.style.display = 'none';

        document.getElementById('scanImageBtn').disabled = false;
    };
    reader.readAsDataURL(file);
}

// Scan Image
async function scanImage() {
    if (!uploadedFile) {
        showError('Please select an image first');
        return;
    }

    const formData = new FormData();
    formData.append('file', uploadedFile);

    if (selectedAllergens.size > 0) {
        formData.append('allergens', Array.from(selectedAllergens).join(','));
    }

    showLoading(true);
    hideResults();

    try {
        const response = await fetch(`${API_BASE_URL}/scan`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Scan failed');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        console.error('Scan error:', error);
        showError(error.message || 'Failed to scan image. Please try again.');
    } finally {
        showLoading(false);
    }
}

// Scan Text
async function scanText() {
    const text = document.getElementById('ingredientText').value.trim();

    if (!text) {
        showError('Please enter ingredient text');
        return;
    }

    showLoading(true);
    hideResults();

    try {
        const payload = {
            text: text,
            allergens: selectedAllergens.size > 0 ? Array.from(selectedAllergens) : null
        };

        const response = await fetch(`${API_BASE_URL}/scan/text?text=${encodeURIComponent(text)}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Analysis failed');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        console.error('Scan error:', error);
        showError(error.message || 'Failed to analyze text. Please try again.');
    } finally {
        showLoading(false);
    }
}

// Display Results
function displayResults(result) {
    const resultsSection = document.getElementById('resultsSection');
    const safetyStatus = document.getElementById('safetyStatus');
    const detectedText = document.getElementById('detectedText');
    const allergenResults = document.getElementById('allergenResults');
    const ocrStats = document.getElementById('ocrStats');

    // Safety status
    if (result.summary.is_safe) {
        safetyStatus.className = 'safety-status safe';
        safetyStatus.innerHTML = '✅ ' + result.summary.message;
    } else {
        safetyStatus.className = 'safety-status unsafe';
        safetyStatus.innerHTML = '⚠️ ' + result.summary.message;
    }

    // Detected text
    detectedText.textContent = result.cleaned_text || result.original_text;

    // Allergen results
    if (result.summary.allergens && result.summary.allergens.length > 0) {
        allergenResults.innerHTML = '';
        result.summary.allergens.forEach(allergen => {
            const allergenDiv = document.createElement('div');
            allergenDiv.className = 'allergen-item';
            allergenDiv.innerHTML = `
                <h4>${allergen.allergen.replace('_', ' ')}</h4>
                <div class="category">${allergen.category}</div>
                <div class="matches">
                    Found ${allergen.match_count} match(es):
                    ${allergen.matched_terms.map(term =>
                        `<span class="match-badge">${term}</span>`
                    ).join('')}
                </div>
            `;
            allergenResults.appendChild(allergenDiv);
        });
    } else {
        allergenResults.innerHTML = '<div class="no-allergens">✅ No allergens detected</div>';
    }

    // OCR stats (if available)
    if (result.confidence !== null && result.confidence !== undefined) {
        document.getElementById('confidence').textContent = result.confidence;
        document.getElementById('wordCount').textContent = result.word_count || 0;
        ocrStats.style.display = 'flex';
    } else {
        ocrStats.style.display = 'none';
    }

    resultsSection.style.display = 'block';
}

// Show/Hide Loading
function showLoading(show) {
    document.getElementById('loadingSpinner').style.display = show ? 'block' : 'none';
}

// Hide Results
function hideResults() {
    document.getElementById('resultsSection').style.display = 'none';
}

// Show Error
function showError(message) {
    alert(message); // Simple error display - can be enhanced with a custom modal
}
