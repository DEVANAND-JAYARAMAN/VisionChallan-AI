// DOM Elements
const boundingBoxesContainer = document.querySelector('.bounding-boxes');
const statCards = document.querySelectorAll('.stat-card');
const liveIndicator = document.querySelector('.live-indicator');

// Sample data for demonstration
const sampleViolations = [
    { id: 1, type: 'helmet', x: 10, y: 20, width: 150, height: 200 },
    { id: 2, type: 'no-helmet', x: 300, y: 150, width: 180, height: 250 },
    { id: 3, type: 'helmet', x: 500, y: 80, width: 120, height: 180 },
    { id: 4, type: 'no-helmet', x: 700, y: 220, width: 200, height: 280 },
];

// Initialize the interface
document.addEventListener('DOMContentLoaded', () => {
    console.log('VisionChallan AI Interface Loaded');
    
    // Create bounding boxes
    createBoundingBoxes();
    
    // Add hover effects to stat cards
    addStatCardHoverEffects();
    
    // Simulate real-time updates
    simulateRealTimeUpdates();
    
    // Add click events to stat cards
    addStatCardClickEvents();
});

// Create bounding boxes for detected violations
function createBoundingBoxes() {
    boundingBoxesContainer.innerHTML = '';
    
    sampleViolations.forEach(violation => {
        const box = document.createElement('div');
        box.className = `bounding-box ${violation.type === 'helmet' ? 'helmet' : ''}`;
        box.style.left = `${violation.x}px`;
        box.style.top = `${violation.y}px`;
        box.style.width = `${violation.width}px`;
        box.style.height = `${violation.height}px`;
        
        // Add label to bounding box
        const label = document.createElement('div');
        label.className = 'box-label';
        label.textContent = violation.type === 'helmet' ? 'Helmet' : 'No Helmet';
        label.style.position = 'absolute';
        label.style.top = '-25px';
        label.style.left = '0';
        label.style.backgroundColor = violation.type === 'helmet' ? '#2a9d8f' : '#e63946';
        label.style.color = 'white';
        label.style.padding = '2px 8px';
        label.style.borderRadius = '4px';
        label.style.fontSize = '12px';
        label.style.fontWeight = 'bold';
        
        box.appendChild(label);
        boundingBoxesContainer.appendChild(box);
    });
}

// Add hover effects to stat cards
function addStatCardHoverEffects() {
    statCards.forEach(card => {
        card.addEventListener('mouseenter', () => {
            card.style.transform = 'translateY(-5px)';
            card.style.boxShadow = '0 12px 40px rgba(0, 0, 0, 0.4)';
        });
        
        card.addEventListener('mouseleave', () => {
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = 'var(--card-shadow)';
        });
    });
}

// Simulate real-time updates
function simulateRealTimeUpdates() {
    // Update stats periodically
    setInterval(() => {
        updateStats();
    }, 3000);
    
    // Simulate live indicator pulse
    setInterval(() => {
        liveIndicator.classList.toggle('pulsing');
    }, 2000);
}

// Update statistics values
function updateStats() {
    // Get current values
    const helmetValue = document.querySelector('.stat-card:nth-child(1) .stat-value');
    const noHelmetValue = document.querySelector('.stat-card:nth-child(2) .stat-value');
    const vehicleCount = document.querySelector('.stat-card:nth-child(3) .stat-value');
    const violationsCount = document.querySelector('.stat-card:nth-child(4) .stat-value');
    const fpsValue = document.querySelector('.stat-card:nth-child(5) .stat-value');
    
    // Simulate random updates
    helmetValue.textContent = Math.floor(Math.random() * 20) + 10;
    noHelmetValue.textContent = Math.floor(Math.random() * 15) + 5;
    vehicleCount.textContent = Math.floor(Math.random() * 50) + 30;
    violationsCount.textContent = Math.floor(Math.random() * 30) + 15;
    fpsValue.textContent = Math.floor(Math.random() * 10) + 20;
}

// Add click events to stat cards
function addStatCardClickEvents() {
    statCards.forEach((card, index) => {
        card.addEventListener('click', () => {
            // Highlight clicked card
            card.style.transform = 'scale(1.05)';
            card.style.boxShadow = '0 0 20px rgba(255, 107, 53, 0.7)';
            
            // Reset after delay
            setTimeout(() => {
                card.style.transform = '';
                card.style.boxShadow = 'var(--card-shadow)';
            }, 500);
            
            // Show alert with card info
            const label = card.querySelector('.stat-label').textContent;
            alert(`Clicked on: ${label}`);
        });
    });
}

// Function to add new bounding boxes dynamically
function addNewBoundingBox(violationType, x, y, width, height) {
    const box = document.createElement('div');
    box.className = `bounding-box ${violationType === 'helmet' ? 'helmet' : ''}`;
    box.style.left = `${x}px`;
    box.style.top = `${y}px`;
    box.style.width = `${width}px`;
    box.style.height = `${height}px`;
    
    // Add label to bounding box
    const label = document.createElement('div');
    label.className = 'box-label';
    label.textContent = violationType === 'helmet' ? 'Helmet' : 'No Helmet';
    label.style.position = 'absolute';
    label.style.top = '-25px';
    label.style.left = '0';
    label.style.backgroundColor = violationType === 'helmet' ? '#2a9d8f' : '#e63946';
    label.style.color = 'white';
    label.style.padding = '2px 8px';
    label.style.borderRadius = '4px';
    label.style.fontSize = '12px';
    label.style.fontWeight = 'bold';
    
    box.appendChild(label);
    boundingBoxesContainer.appendChild(box);
    
    // Add animation effect
    box.style.animation = 'pulseBox 0.5s';
    setTimeout(() => {
        box.style.animation = '';
    }, 500);
}

// Function to simulate new detections
function simulateNewDetection() {
    const types = ['helmet', 'no-helmet'];
    const type = types[Math.floor(Math.random() * types.length)];
    
    const x = Math.floor(Math.random() * 600) + 50;
    const y = Math.floor(Math.random() * 300) + 50;
    const width = Math.floor(Math.random() * 100) + 100;
    const height = Math.floor(Math.random() * 100) + 150;
    
    addNewBoundingBox(type, x, y, width, height);
}

// Simulate new detections every 5 seconds
setInterval(simulateNewDetection, 5000);

// Add keyboard shortcuts for quick actions
document.addEventListener('keydown', (event) => {
    switch(event.key) {
        case ' ':
            event.preventDefault();
            // Toggle live indicator
            liveIndicator.classList.toggle('pulsing');
            break;
        case 'r':
            // Refresh stats
            updateStats();
            break;
        case 'n':
            // Add new detection
            simulateNewDetection();
            break;
    }
});