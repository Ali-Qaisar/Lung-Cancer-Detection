// AI Lung Cancer Detection - Enhanced Frontend with Anime.js

let selectedFile = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initAnimations();
    initEventListeners();
});

// Initialize entrance animations
function initAnimations() {
    // Header animation
    anime({
        targets: '.header',
        opacity: [0, 1],
        translateY: [-50, 0],
        duration: 1200,
        easing: 'easeOutExpo'
    });

    // Logo pulse
    anime({
        targets: '.logo-container',
        scale: [0.8, 1],
        opacity: [0, 1],
        duration: 800,
        easing: 'easeOutElastic(1, .6)',
        delay: 200
    });

    // Cards stagger animation
    anime({
        targets: '.main-wrapper',
        opacity: [0, 1],
        translateY: [30, 0],
        duration: 1000,
        easing: 'easeOutExpo',
        delay: 400
    });

    // Disclaimer animation
    anime({
        targets: '.disclaimer',
        opacity: [0, 1],
        translateY: [20, 0],
        duration: 800,
        easing: 'easeOutExpo',
        delay: 800
    });

    // Continuous logo animation
    anime({
        targets: '.logo-container i',
        scale: [1, 1.1, 1],
        duration: 3000,
        easing: 'easeInOutSine',
        loop: true
    });

    // Upload icon pulse
    anime({
        targets: '.upload-icon-wrapper',
        scale: [1, 1.05, 1],
        duration: 2000,
        easing: 'easeInOutSine',
        loop: true
    });
}

// Initialize event listeners
function initEventListeners() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');
    const analyzeBtn = document.getElementById('analyzeBtn');

    // Click to upload
    uploadZone.addEventListener('click', () => fileInput.click());

    // File selection
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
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
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            handleFile(file);
        } else {
            showNotification('Please upload a valid image file', 'error');
        }
    });

    // Analyze button
    analyzeBtn.addEventListener('click', analyzeImage);
}

// Handle file selection
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

// Handle file upload
function handleFile(file) {
    selectedFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
        const previewContainer = document.getElementById('previewContainer');
        const previewImage = document.getElementById('previewImage');
        const analyzeBtn = document.getElementById('analyzeBtn');
        const resultsPlaceholder = document.getElementById('resultsPlaceholder');
        const resultsContent = document.getElementById('resultsContent');

        previewImage.src = e.target.result;
        previewContainer.style.display = 'block';
        analyzeBtn.style.display = 'block';
        
        // Hide results if showing
        if (resultsContent) resultsContent.style.display = 'none';
        if (resultsPlaceholder) resultsPlaceholder.style.display = 'none';

        // Animate preview with bounce effect
        anime({
            targets: previewContainer,
            opacity: [0, 1],
            scale: [0.8, 1],
            rotate: [5, 0],
            duration: 800,
            easing: 'easeOutElastic(1, .6)'
        });
        
        // Animate image loading
        anime({
            targets: previewImage,
            opacity: [0, 1],
            scale: [1.1, 1],
            duration: 600,
            delay: 200,
            easing: 'easeOutExpo'
        });

        // Animate button with pulse
        anime({
            targets: analyzeBtn,
            opacity: [0, 1],
            translateY: [30, 0],
            scale: [0.9, 1],
            duration: 700,
            easing: 'easeOutElastic(1, .8)',
            delay: 300,
            complete: () => {
                // Continuous subtle pulse
                anime({
                    targets: analyzeBtn,
                    scale: [1, 1.02, 1],
                    duration: 2000,
                    easing: 'easeInOutSine',
                    loop: true
                });
            }
        });
        
        // Animate upload zone success
        const uploadZone = document.getElementById('uploadZone');
        if (uploadZone) {
            anime({
                targets: uploadZone,
                borderColor: ['#6366f1', '#10b981'],
                duration: 500,
                easing: 'easeOutExpo'
            });
        }

        showNotification('Image uploaded successfully!', 'success');
    };
    reader.readAsDataURL(file);
}

// Analyze image
async function analyzeImage() {
    if (!selectedFile) {
        showNotification('Please select an image first', 'error');
        return;
    }

    const analyzeBtn = document.getElementById('analyzeBtn');
    const resultsPlaceholder = document.getElementById('resultsPlaceholder');
    const loadingContainer = document.getElementById('loadingContainer');
    const resultsContent = document.getElementById('resultsContent');

    // Check if required elements exist
    if (!analyzeBtn) {
        console.error('analyzeBtn element not found');
        return;
    }
    if (!loadingContainer) {
        console.error('loadingContainer element not found');
        showNotification('Page elements not loaded properly. Please refresh the page.', 'error');
        return;
    }

    // Update button state with animation
    anime({
        targets: analyzeBtn,
        scale: [1, 0.95],
        duration: 200,
        easing: 'easeInExpo',
        complete: () => {
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<span><i class="fas fa-spinner fa-spin"></i> Analyzing...</span>';
            anime({
                targets: analyzeBtn,
                scale: [0.95, 1],
                duration: 200,
                easing: 'easeOutExpo'
            });
        }
    });

    // Hide previous results
    resultsPlaceholder.style.display = 'none';
    resultsContent.style.display = 'none';
    
    // Show loading with animation
    loadingContainer.style.display = 'block';
    
    // Animate loading container entrance
    anime({
        targets: loadingContainer,
        opacity: [0, 1],
        scale: [0.9, 1],
        duration: 500,
        easing: 'easeOutExpo'
    });
    
    // Animate spinner
    const spinner = loadingContainer.querySelector('.spinner');
    if (spinner) {
        anime({
            targets: spinner,
            rotate: [0, 360],
            duration: 1000,
            easing: 'linear',
            loop: true
        });
    }
    
    // Animate loading text
    anime({
        targets: loadingContainer.querySelectorAll('div'),
        opacity: [0, 1],
        translateY: [10, 0],
        delay: anime.stagger(100),
        duration: 500,
        easing: 'easeOutExpo'
    });

    try {
        // Prepare form data
        const formData = new FormData();
        formData.append('file', selectedFile);

        // Send request
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });

        // Check if response is ok
        if (!response.ok) {
            let errorMessage = 'Server error occurred';
            try {
                const errorData = await response.json();
                errorMessage = errorData.error || errorMessage;
            } catch (e) {
                errorMessage = `HTTP ${response.status}: ${response.statusText}`;
            }
            throw new Error(errorMessage);
        }

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        // Hide loading
        if (loadingContainer) loadingContainer.style.display = 'none';

        // Display results
        if (data.success !== false) {
            displayResults(data);
            showNotification('Analysis complete!', 'success');
        } else {
            throw new Error(data.message || 'Analysis failed');
        }

    } catch (error) {
        console.error('Error:', error);
        const errorMsg = error.message || 'Unknown error occurred';
        showNotification('Analysis failed: ' + errorMsg, 'error');
        
        if (loadingContainer) loadingContainer.style.display = 'none';
        if (resultsPlaceholder) resultsPlaceholder.style.display = 'block';
    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.innerHTML = '<span><i class="fas fa-brain"></i> Analyze with AI</span>';
    }
}

// Display results
function displayResults(data) {
    const resultsContent = document.getElementById('resultsContent');
    const predictionResult = document.getElementById('predictionResult');
    const recommendationCard = document.getElementById('recommendationCard');
    const resultsPlaceholder = document.getElementById('resultsPlaceholder');

    // Check if required elements exist
    if (!resultsContent) {
        console.error('resultsContent element not found');
        return;
    }

    // Hide placeholder if it exists
    if (resultsPlaceholder) {
        resultsPlaceholder.style.display = 'none';
    }

    // Show results
    resultsContent.style.display = 'block';

    // Update prediction
    const predictionValue = document.getElementById('predictionValue');
    const predictionIconLarge = document.getElementById('predictionIconLarge');
    const confidencePercentage = document.getElementById('confidencePercentage');
    const confidenceBarFill = document.getElementById('confidenceBarFill');

    predictionValue.textContent = data.prediction.toUpperCase();
    predictionValue.style.color = data.recommendation.color;
    predictionIconLarge.textContent = data.recommendation.icon;
    predictionIconLarge.style.background = data.recommendation.color;
    confidencePercentage.textContent = data.confidence + '%';
    confidencePercentage.style.color = data.recommendation.color;

    // Animate confidence bar with shimmer effect
    confidenceBarFill.style.background = `linear-gradient(90deg, ${data.recommendation.color}, ${data.recommendation.color}dd)`;
    
    // Animate bar fill
    anime({
        targets: confidenceBarFill,
        width: data.confidence + '%',
        duration: 2000,
        easing: 'easeOutExpo',
        delay: 500
    });
    
    // Add shimmer effect
    const shimmer = document.createElement('div');
    shimmer.style.cssText = `
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    `;
    confidenceBarFill.appendChild(shimmer);
    
    // Add shimmer keyframes if not exists
    if (!document.getElementById('shimmer-style')) {
        const style = document.createElement('style');
        style.id = 'shimmer-style';
        style.textContent = `
            @keyframes shimmer {
                0% { left: -100%; }
                100% { left: 100%; }
            }
        `;
        document.head.appendChild(style);
    }

    // Update probabilities
    const probabilitiesContainer = document.getElementById('probabilitiesContainer');
    const probItems = Object.entries(data.probabilities)
        .sort((a, b) => b[1] - a[1])
        .map(([name, value]) => {
            const color = getColorForClass(name);
            return `
                <div class="prob-item">
                    <div class="prob-header">
                        <span class="prob-name">${name}</span>
                        <span class="prob-percentage" style="color: ${color}">${value.toFixed(1)}%</span>
                    </div>
                    <div class="prob-bar-container">
                        <div class="prob-bar-fill" style="width: 0%; background: ${color};" data-width="${value}"></div>
                    </div>
                </div>
            `;
        }).join('');

    probabilitiesContainer.innerHTML = probItems;

    // Animate probability bars with stagger and bounce
    setTimeout(() => {
        document.querySelectorAll('.prob-bar-fill').forEach((bar, index) => {
            anime({
                targets: bar,
                width: bar.dataset.width + '%',
                duration: 1500,
                delay: index * 150,
                easing: 'easeOutElastic(1, .6)'
            });
        });
        
        // Animate probability items entrance
        anime({
            targets: '.prob-item',
            opacity: [0, 1],
            translateX: [-30, 0],
            duration: 600,
            delay: anime.stagger(100, {start: 300}),
            easing: 'easeOutExpo'
        });
    }, 300);

    // Update recommendation
    const recommendationIcon = document.getElementById('recommendationIcon');
    const recommendationLevel = document.getElementById('recommendationLevel');
    const recommendationMessage = document.getElementById('recommendationMessage');

    recommendationIcon.textContent = data.recommendation.icon;
    recommendationIcon.style.background = data.recommendation.color + '20';
    recommendationIcon.style.color = data.recommendation.color;
    recommendationLevel.textContent = data.recommendation.level;
    recommendationLevel.style.color = data.recommendation.color;
    recommendationMessage.textContent = data.recommendation.message;
    recommendationCard.style.borderLeftColor = data.recommendation.color;

    // Animate prediction result with bounce
    anime({
        targets: predictionResult,
        opacity: [0, 1],
        scale: [0.8, 1],
        rotate: [-5, 0],
        duration: 1000,
        easing: 'easeOutElastic(1, .6)'
    });
    
    // Animate prediction icon
    anime({
        targets: predictionIconLarge,
        scale: [0, 1],
        rotate: [180, 0],
        duration: 800,
        delay: 200,
        easing: 'easeOutElastic(1, .8)'
    });
    
    // Animate prediction value
    anime({
        targets: predictionValue,
        opacity: [0, 1],
        translateY: [20, 0],
        scale: [0.8, 1],
        duration: 600,
        delay: 400,
        easing: 'easeOutExpo'
    });
    
    // Animate confidence percentage
    anime({
        targets: confidencePercentage,
        opacity: [0, 1],
        scale: [0, 1],
        duration: 600,
        delay: 600,
        easing: 'easeOutElastic(1, .8)'
    });

    // Animate recommendation card with slide
    anime({
        targets: recommendationCard,
        opacity: [0, 1],
        scale: [0.9, 1],
        translateX: [50, 0],
        duration: 800,
        delay: 600,
        easing: 'easeOutExpo'
    });
    
    // Animate recommendation icon
    anime({
        targets: recommendationIcon,
        scale: [0, 1],
        rotate: [180, 0],
        duration: 600,
        delay: 800,
        easing: 'easeOutElastic(1, .8)'
    });
    
    // Animate recommendation text
    anime({
        targets: [recommendationLevel, recommendationMessage],
        opacity: [0, 1],
        translateY: [10, 0],
        delay: anime.stagger(100, {start: 900}),
        duration: 500,
        easing: 'easeOutExpo'
    });

    // Scroll to results on mobile
    if (window.innerWidth <= 1024) {
        setTimeout(() => {
            document.querySelector('.results-card').scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start' 
            });
        }, 400);
    }
}

// Get color for class
function getColorForClass(className) {
    const name = className.toLowerCase();
    if (name.includes('malignant')) return '#ef4444';
    if (name.includes('bengin') || name.includes('benign')) return '#f59e0b';
    return '#10b981';
}

// Show notification with enhanced animations
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    const colors = {
        success: '#10b981',
        error: '#ef4444',
        info: '#6366f1'
    };
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${colors[type] || colors.info};
        color: white;
        padding: 16px 24px;
        border-radius: 15px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        z-index: 10000;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 12px;
        max-width: 400px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
    `;

    const icons = {
        success: '✓',
        error: '✕',
        info: 'ℹ'
    };
    const icon = icons[type] || icons.info;
    
    notification.innerHTML = `
        <span style="font-size: 1.3em; display: inline-block;">${icon}</span>
        <span>${message}</span>
    `;

    document.body.appendChild(notification);

    // Animate icon first
    const iconSpan = notification.querySelector('span');
    anime({
        targets: iconSpan,
        scale: [0, 1.2, 1],
        rotate: [180, 0],
        duration: 600,
        easing: 'easeOutElastic(1, .8)'
    });

    // Animate notification entrance
    anime({
        targets: notification,
        translateX: [400, 0],
        opacity: [0, 1],
        scale: [0.8, 1],
        duration: 600,
        easing: 'easeOutElastic(1, .6)'
    });
    
    // Continuous pulse for important notifications
    if (type === 'error') {
        anime({
            targets: notification,
            scale: [1, 1.05, 1],
            duration: 2000,
            easing: 'easeInOutSine',
            loop: true,
            delay: 1000
        });
    }

    // Remove after 4 seconds with exit animation
    setTimeout(() => {
        anime({
            targets: notification,
            translateX: [0, 400],
            opacity: [1, 0],
            scale: [1, 0.8],
            rotate: [0, 10],
            duration: 500,
            easing: 'easeInExpo',
            complete: () => notification.remove()
        });
    }, 4000);
}

// Enhanced button interactions
document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (analyzeBtn) {
        analyzeBtn.addEventListener('mouseenter', () => {
            if (!analyzeBtn.disabled) {
                anime({
                    targets: analyzeBtn,
                    scale: 1.05,
                    boxShadow: '0 20px 50px rgba(102, 126, 234, 0.4)',
                    duration: 300,
                    easing: 'easeOutExpo'
                });
            }
        });

        analyzeBtn.addEventListener('mouseleave', () => {
            anime({
                targets: analyzeBtn,
                scale: 1,
                boxShadow: '0 10px 30px rgba(102, 126, 234, 0.3)',
                duration: 300,
                easing: 'easeOutExpo'
            });
        });
        
        analyzeBtn.addEventListener('mousedown', () => {
            if (!analyzeBtn.disabled) {
                anime({
                    targets: analyzeBtn,
                    scale: 0.95,
                    duration: 100,
                    easing: 'easeInExpo'
                });
            }
        });
        
        analyzeBtn.addEventListener('mouseup', () => {
            if (!analyzeBtn.disabled) {
                anime({
                    targets: analyzeBtn,
                    scale: 1.05,
                    duration: 100,
                    easing: 'easeOutExpo'
                });
            }
        });
    }
    
    // Add ripple effect to stat cards
    document.querySelectorAll('.stat-card').forEach(card => {
        card.addEventListener('mouseenter', () => {
            anime({
                targets: card.querySelector('.stat-icon'),
                scale: [1, 1.1, 1],
                rotate: [0, 5, -5, 0],
                duration: 600,
                easing: 'easeOutElastic(1, .6)'
            });
        });
    });
});
