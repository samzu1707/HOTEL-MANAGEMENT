/**
 * Hotel Management System - Main JavaScript
 * Contains common functions used across all pages
 */

// ========================================
// CONFIGURATION
// ========================================

// API Base URL
const API_BASE_URL = 'http://localhost:5000/api';

// ========================================
// STATISTICS FUNCTIONS
// ========================================

/**
 * Load hotel statistics from API
 * Displays statistics on home page
 */
function loadStatistics() {
    // Show loading state
    document.getElementById('totalCustomers').textContent = '...';
    document.getElementById('totalRooms').textContent = '...';
    document.getElementById('availableRooms').textContent = '...';
    document.getElementById('occupiedRooms').textContent = '...';
    document.getElementById('totalRevenue').textContent = '$...';
    document.getElementById('confirmedBookings').textContent = '...';
    
    // Fetch statistics from API
    fetch(`${API_BASE_URL}/statistics`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                const stats = data.data;
                
                // Update statistics in the DOM
                document.getElementById('totalCustomers').textContent = stats.total_customers || 0;
                document.getElementById('totalRooms').textContent = stats.total_rooms || 0;
                document.getElementById('availableRooms').textContent = stats.available_rooms || 0;
                document.getElementById('occupiedRooms').textContent = stats.occupied_rooms || 0;
                document.getElementById('totalRevenue').textContent = 
                    '$' + (stats.total_revenue ? stats.total_revenue.toFixed(2) : '0.00');
                document.getElementById('confirmedBookings').textContent = stats.confirmed_bookings || 0;
            }
        })
        .catch(error => {
            console.error('Error loading statistics:', error);
            // Show error state
            document.getElementById('totalCustomers').textContent = 'Error';
            document.getElementById('totalRooms').textContent = 'Error';
        });
}

// ========================================
// MESSAGE DISPLAY FUNCTIONS
// ========================================

/**
 * Display a message to the user
 * @param {string} type - Type of message: 'success', 'error', 'info', 'warning'
 * @param {string} message - Message text
 * @param {string} containerId - ID of container to display message in
 * @param {number} duration - Duration to show message (milliseconds)
 */
function showMessage(type, message, containerId = 'bookingMessages', duration = 5000) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `${type}-message`;
    messageDiv.innerHTML = message;
    
    container.appendChild(messageDiv);
    
    // Auto-remove message after duration
    if (duration > 0) {
        setTimeout(() => {
            messageDiv.remove();
        }, duration);
    }
}

/**
 * Clear all messages from a container
 * @param {string} containerId - ID of container
 */
function clearMessages(containerId = 'bookingMessages') {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '';
    }
}

// ========================================
// FORM VALIDATION FUNCTIONS
// ========================================

/**
 * Validate email format
 * @param {string} email - Email to validate
 * @returns {boolean} - True if valid email
 */
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Validate phone number (at least 10 digits)
 * @param {string} phone - Phone number to validate
 * @returns {boolean} - True if valid phone
 */
function validatePhone(phone) {
    const phoneRegex = /^[0-9]{10,}$/;
    return phoneRegex.test(phone.replace(/\D/g, ''));
}

/**
 * Validate date is not in the past
 * @param {string} dateString - Date in YYYY-MM-DD format
 * @returns {boolean} - True if date is valid
 */
function validateFutureDate(dateString) {
    const selectedDate = new Date(dateString);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return selectedDate >= today;
}

// ========================================
// FORM HELPER FUNCTIONS
// ========================================

/**
 * Get form data as object
 * @param {string} formId - ID of the form
 * @returns {object} - Form data as key-value pairs
 */
function getFormData(formId) {
    const form = document.getElementById(formId);
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    return data;
}

/**
 * Reset form fields
 * @param {string} formId - ID of the form
 */
function resetForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.reset();
    }
}

/**
 * Disable all inputs in a form
 * @param {string} formId - ID of the form
 * @param {boolean} disabled - Whether to disable
 */
function disableFormInputs(formId, disabled = true) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const inputs = form.querySelectorAll('input, select, textarea, button');
    inputs.forEach(input => {
        input.disabled = disabled;
    });
}

// ========================================
// DATE HELPER FUNCTIONS
// ========================================

/**
 * Calculate number of nights between two dates
 * @param {string} checkInDate - Check-in date (YYYY-MM-DD)
 * @param {string} checkOutDate - Check-out date (YYYY-MM-DD)
 * @returns {number} - Number of nights
 */
function calculateNights(checkInDate, checkOutDate) {
    const checkIn = new Date(checkInDate);
    const checkOut = new Date(checkOutDate);
    const nights = Math.floor((checkOut - checkIn) / (1000 * 60 * 60 * 24));
    return Math.max(0, nights);
}

/**
 * Format date to readable format
 * @param {string} dateString - Date in YYYY-MM-DD format
 * @returns {string} - Formatted date
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    const date = new Date(dateString + 'T00:00:00');
    return date.toLocaleDateString('en-US', options);
}

/**
 * Get minimum date for input (today)
 * @returns {string} - Today's date in YYYY-MM-DD format
 */
function getMinDate() {
    const today = new Date();
    return today.toISOString().split('T')[0];
}

/**
 * Get date string for X days from now
 * @param {number} days - Number of days
 * @returns {string} - Date in YYYY-MM-DD format
 */
function getDateFromNow(days) {
    const date = new Date();
    date.setDate(date.getDate() + days);
    return date.toISOString().split('T')[0];
}

// ========================================
// CURRENCY FUNCTIONS
// ========================================

/**
 * Format currency value
 * @param {number} amount - Amount to format
 * @returns {string} - Formatted currency string
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// ========================================
// LOCAL STORAGE FUNCTIONS
// ========================================

/**
 * Save data to browser's local storage
 * @param {string} key - Storage key
 * @param {*} value - Value to store
 */
function saveToStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
        console.error('Error saving to storage:', error);
    }
}

/**
 * Get data from browser's local storage
 * @param {string} key - Storage key
 * @returns {*} - Stored value or null
 */
function getFromStorage(key) {
    try {
        const value = localStorage.getItem(key);
        return value ? JSON.parse(value) : null;
    } catch (error) {
        console.error('Error reading from storage:', error);
        return null;
    }
}

/**
 * Remove data from browser's local storage
 * @param {string} key - Storage key
 */
function removeFromStorage(key) {
    try {
        localStorage.removeItem(key);
    } catch (error) {
        console.error('Error removing from storage:', error);
    }
}

// ========================================
// API HELPER FUNCTIONS
// ========================================

/**
 * Make API GET request
 * @param {string} endpoint - API endpoint
 * @returns {Promise} - Promise with response data
 */
async function apiGet(endpoint) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('API Error:', error);
        return { status: 'error', message: 'Network error' };
    }
}

/**
 * Make API POST request
 * @param {string} endpoint - API endpoint
 * @param {object} payload - Data to send
 * @returns {Promise} - Promise with response data
 */
async function apiPost(endpoint, payload) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('API Error:', error);
        return { status: 'error', message: 'Network error' };
    }
}

// ========================================
// UTILITY FUNCTIONS
// ========================================

/**
 * Generate unique ID
 * @returns {string} - Unique ID
 */
function generateId() {
    return '_' + Math.random().toString(36).substr(2, 9);
}

/**
 * Check if internet is available
 * @returns {Promise<boolean>} - True if online
 */
async function isOnline() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`, { method: 'HEAD' });
        return response.ok;
    } catch (error) {
        return false;
    }
}

/**
 * Scroll to element smoothly
 * @param {string} elementId - ID of element to scroll to
 */
function scrollToElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
    }
}

/**
 * Scroll to top of page
 */
function scrollToTop() {
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Show loading spinner
 * @param {string} containerId - Container ID for spinner
 */
function showLoading(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '<div class="loading">Loading...</div>';
    }
}

/**
 * Hide loading spinner
 * @param {string} containerId - Container ID
 */
function hideLoading(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '';
    }
}

// ========================================
// INITIALIZATION
// ========================================

/**
 * Initialize page on load
 */
document.addEventListener('DOMContentLoaded', function() {
    // Check if API is available
    isOnline().then(online => {
        if (!online) {
            console.warn('⚠️ API server is not available. Make sure Flask backend is running.');
        }
    });
    
    // Set minimum dates for date inputs
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const minDate = getMinDate();
    dateInputs.forEach(input => {
        if (!input.getAttribute('min')) {
            input.setAttribute('min', minDate);
        }
    });
});

/**
 * Log message to console (for debugging)
 * @param {string} message - Message to log
 * @param {*} data - Optional data to log
 */
function debugLog(message, data = null) {
    console.log(`🔍 [DEBUG] ${message}`, data);
}
