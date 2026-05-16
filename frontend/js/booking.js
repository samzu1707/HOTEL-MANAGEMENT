/**
 * Hotel Management System - Booking Functions
 * Contains all booking-related JavaScript functions
 */

// ========================================
// GLOBAL VARIABLES
// ========================================

let selectedCustomerId = null;
let selectedRoomId = null;
let selectedRoom = null;
let bookingData = {
    customer_id: null,
    room_id: null,
    check_in: null,
    check_out: null,
    number_of_guests: null,
    total_price: 0,
    special_requests: ''
};

// ========================================
// CUSTOMER SELECTION FUNCTIONS
// ========================================

/**
 * Load customers from API into select dropdown
 */
function loadCustomers() {
    const customerSelect = document.getElementById('customerSelect');
    if (!customerSelect) return;
    
    fetch(`${API_BASE_URL}/customers`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.data) {
                // Add customers to select dropdown
                data.data.forEach(customer => {
                    const option = document.createElement('option');
                    option.value = customer.customer_id;
                    option.textContent = `${customer.name} - ${customer.email}`;
                    customerSelect.appendChild(option);
                });
            }
        })
        .catch(error => console.error('Error loading customers:', error));
}

/**
 * Handle customer selection change
 */
function handleCustomerChange() {
    const customerSelect = document.getElementById('customerSelect');
    const newCustomerForm = document.getElementById('newCustomerForm');
    
    if (customerSelect.value === 'new') {
        // Show new customer form
        newCustomerForm.style.display = 'block';
        selectedCustomerId = null;
    } else if (customerSelect.value === '') {
        // Hide new customer form
        newCustomerForm.style.display = 'none';
        selectedCustomerId = null;
    } else {
        // Hide new customer form and select customer
        newCustomerForm.style.display = 'none';
        selectedCustomerId = parseInt(customerSelect.value);
    }
}

/**
 * Create new customer and add to system
 */
function createNewCustomer() {
    const name = document.getElementById('customerName').value.trim();
    const phone = document.getElementById('customerPhone').value.trim();
    const email = document.getElementById('customerEmail').value.trim();
    const address = document.getElementById('customerAddress').value.trim();
    
    // Validate inputs
    if (!name || !phone || !email || !address) {
        showMessage('error', '❌ Please fill in all customer details');
        return;
    }
    
    if (!validateEmail(email)) {
        showMessage('error', '❌ Invalid email format');
        return;
    }
    
    if (!validatePhone(phone)) {
        showMessage('error', '❌ Phone must be at least 10 digits');
        return;
    }
    
    // Send request to API
    fetch(`${API_BASE_URL}/customers`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name, phone, email, address })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Clear form
            document.getElementById('customerName').value = '';
            document.getElementById('customerPhone').value = '';
            document.getElementById('customerEmail').value = '';
            document.getElementById('customerAddress').value = '';
            
            // Select the new customer
            selectedCustomerId = data.data.customer_id;
            document.getElementById('customerSelect').value = selectedCustomerId;
            document.getElementById('newCustomerForm').style.display = 'none';
            
            showMessage('success', `✅ Customer "${name}" registered successfully!`);
        } else {
            showMessage('error', `❌ Error: ${data.message}`);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showMessage('error', '❌ Error registering customer');
    });
}

// ========================================
// STEP NAVIGATION FUNCTIONS
// ========================================

/**
 * Navigate to next step
 * @param {number} stepNumber - Step number to go to
 */
function nextStep(stepNumber) {
    // Validate current step before proceeding
    if (stepNumber === 2 && !validateStep1()) return;
    if (stepNumber === 3 && !validateStep2()) return;
    if (stepNumber === 4) {
        if (!validateStep3()) return;
        confirmBooking();
        return;
    }

    showStep(stepNumber);
    
    // Show target step
    const stepMap = {
        1: 'customerStep',
        2: 'roomStep',
        3: 'bookingDetailsStep',
        4: 'confirmationStep'
    };
    
    const targetStep = document.getElementById(stepMap[stepNumber]);
    if (targetStep) {
        targetStep.classList.remove('hidden');
    }
    
    // Update step indicator
    updateStepIndicator(stepNumber);
    
    // Scroll to top
    scrollToTop();
}

/**
 * Navigate to previous step
 * @param {number} stepNumber - Step number to go to
 */
function previousStep(stepNumber) {
    showStep(stepNumber);
}

function showStep(stepNumber) {
    document.querySelectorAll('.form-section').forEach(section => {
        section.classList.add('hidden');
    });

    const stepMap = {
        1: 'customerStep',
        2: 'roomStep',
        3: 'bookingDetailsStep',
        4: 'confirmationStep'
    };

    const targetStep = document.getElementById(stepMap[stepNumber]);
    if (targetStep) {
        targetStep.classList.remove('hidden');
    }

    updateStepIndicator(stepNumber);
    scrollToTop();
}

/**
 * Update step indicator UI
 * @param {number} activeStep - Current active step
 */
function updateStepIndicator(activeStep) {
    for (let i = 1; i <= 4; i++) {
        const step = document.getElementById(`step${i}`);
        if (step) {
            if (i < activeStep) {
                step.classList.add('completed');
                step.classList.remove('active');
            } else if (i === activeStep) {
                step.classList.add('active');
                step.classList.remove('completed');
            } else {
                step.classList.remove('active', 'completed');
            }
        }
    }
}

// ========================================
// VALIDATION FUNCTIONS
// ========================================

/**
 * Validate Step 1: Customer Selection
 * @returns {boolean}
 */
function validateStep1() {
    if (selectedCustomerId !== null) {
        return true;
    }
    
    showMessage('error', '❌ Please select or create a customer');
    return false;
}

/**
 * Validate Step 2: Room Selection
 * @returns {boolean}
 */
function validateStep2() {
    const checkIn = document.getElementById('checkIn').value;
    const checkOut = document.getElementById('checkOut').value;
    const guests = document.getElementById('numberOfGuests').value;
    
    if (!checkIn || !checkOut) {
        showMessage('error', '❌ Please select check-in and check-out dates');
        return false;
    }
    
    if (new Date(checkOut) <= new Date(checkIn)) {
        showMessage('error', '❌ Check-out date must be after check-in date');
        return false;
    }
    
    if (selectedRoomId === null) {
        showMessage('error', '❌ Please select a room');
        return false;
    }
    
    bookingData.check_in = checkIn;
    bookingData.check_out = checkOut;
    bookingData.number_of_guests = parseInt(guests);
    bookingData.room_id = selectedRoomId;
    bookingData.customer_id = selectedCustomerId;
    
    return true;
}

/**
 * Validate Step 3: Booking Details
 * @returns {boolean}
 */
function validateStep3() {
    // Display summary
    displayBookingSummary();
    return true;
}

// ========================================
// ROOM AVAILABILITY FUNCTIONS
// ========================================

/**
 * Find available rooms for selected dates
 */
function findAvailableRooms() {
    const checkIn = document.getElementById('checkIn').value;
    const checkOut = document.getElementById('checkOut').value;
    const guests = parseInt(document.getElementById('numberOfGuests').value);
    
    if (!checkIn || !checkOut) {
        showMessage('error', '❌ Please select both check-in and check-out dates');
        return;
    }
    
    if (new Date(checkOut) <= new Date(checkIn)) {
        showMessage('error', '❌ Check-out date must be after check-in date');
        return;
    }
    
    selectedRoomId = null;
    selectedRoom = null;
    document.getElementById('nextRoomBtn').disabled = true;

    const availableRoomsDisplay = document.getElementById('availableRoomsDisplay');
    availableRoomsDisplay.innerHTML = '<div class="loading">Searching for available rooms...</div>';
    
    fetch(`${API_BASE_URL}/rooms/available`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            check_in: checkIn,
            check_out: checkOut,
            guests: guests
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success' && data.data && data.data.length > 0) {
            displayAvailableRooms(data.data);
        } else {
            availableRoomsDisplay.innerHTML = '<p class="info-message">No rooms available for the selected dates</p>';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        availableRoomsDisplay.innerHTML = '<p class="error-message">Error searching rooms</p>';
    });
}

/**
 * Display available rooms for selection
 * @param {array} rooms - Available rooms
 */
function displayAvailableRooms(rooms) {
    const availableRoomsDisplay = document.getElementById('availableRoomsDisplay');
    availableRoomsDisplay.innerHTML = '<h3>Select a Room:</h3>';
    
    const roomsContainer = document.createElement('div');
    roomsContainer.style.display = 'grid';
    roomsContainer.style.gridTemplateColumns = 'repeat(auto-fit, minmax(250px, 1fr))';
    roomsContainer.style.gap = '1rem';
    
    rooms.forEach(room => {
        const roomCard = document.createElement('div');
        roomCard.className = 'room-card';
        roomCard.style.cursor = 'pointer';
        roomCard.style.border = '2px solid #bdc3c7';
        roomCard.onclick = (event) => selectRoom(room, event);
        roomCard.innerHTML = `
            <div class="room-image">
                <span class="room-type-badge">${room.room_type}</span>
            </div>
            <div class="room-details">
                <h3>Room ${room.room_number}</h3>
                <div class="room-info">
                    <p><strong>Type:</strong> ${room.room_type}</p>
                    <p><strong>Capacity:</strong> ${room.capacity} guests</p>
                    <p><strong>Price:</strong> ${formatCurrency(room.price)}/night</p>
                </div>
                <p style="text-align: center; color: #3498db; font-weight: bold;">Click to Select</p>
            </div>
        `;
        
        roomsContainer.appendChild(roomCard);
    });
    
    availableRoomsDisplay.appendChild(roomsContainer);
}

/**
 * Select a room for booking
 * @param {object} room - Room object
 * @param {Event} event - Click event
 */
function selectRoom(room, event) {
    selectedRoomId = room.room_id;
    selectedRoom = room;
    
    const checkIn = document.getElementById('checkIn').value;
    const checkOut = document.getElementById('checkOut').value;
    const nights = calculateNights(checkIn, checkOut);
    const totalPrice = room.price * nights;
    
    bookingData.room_id = room.room_id;
    bookingData.total_price = totalPrice;
    bookingData.special_requests = document.getElementById('specialRequests') ? document.getElementById('specialRequests').value.trim() : '';
    
    document.querySelectorAll('.room-card').forEach(card => {
        card.style.borderColor = '#bdc3c7';
        card.style.boxShadow = 'none';
    });
    
    if (event && event.currentTarget) {
        event.currentTarget.style.borderColor = '#3498db';
        event.currentTarget.style.boxShadow = '0 0 0 3px rgba(52, 152, 219, 0.2)';
    }
    
    showMessage('success', `✅ Room ${room.room_number} selected!`, 'bookingMessages', 3000);
    document.getElementById('nextRoomBtn').disabled = false;
}

// ========================================
// BOOKING SUMMARY & CONFIRMATION
// ========================================

/**
 * Display booking summary
 */
function displayBookingSummary() {
    const summaryDisplay = document.getElementById('summaryDisplay');
    const checkIn = new Date(bookingData.check_in);
    const checkOut = new Date(bookingData.check_out);
    const nights = Math.max(Math.floor((checkOut - checkIn) / (1000 * 60 * 60 * 24)), 0);
    const room = selectedRoom;

    if (!room) {
        summaryDisplay.innerHTML = '<p class="error-message">Please select a room before confirming your booking.</p>';
        return;
    }

    summaryDisplay.innerHTML = `
        <p><strong>Check-in Date:</strong> ${formatDate(bookingData.check_in)}</p>
        <p><strong>Check-out Date:</strong> ${formatDate(bookingData.check_out)}</p>
        <p><strong>Number of Nights:</strong> ${nights}</p>
        <p><strong>Room:</strong> ${room.room_number} (${room.room_type})</p>
        <p><strong>Number of Guests:</strong> ${bookingData.number_of_guests}</p>
        <p><strong>Price per Night:</strong> ${formatCurrency(room.price)}</p>
        ${bookingData.special_requests ? `<p><strong>Special Requests:</strong> ${bookingData.special_requests}</p>` : ''}
        <hr style="margin: 1rem 0; border: none; border-top: 1px solid #bdc3c7;">
        <p><strong style="font-size: 1.2rem;">Total Price: ${formatCurrency(bookingData.total_price)}</strong></p>
    `;
}

/**
 * Confirm and create booking
 */
function confirmBooking() {
    bookingData.special_requests = document.getElementById('specialRequests') ? document.getElementById('specialRequests').value.trim() : '';
    disableFormInputs('bookingForm', true);
    
    fetch(`${API_BASE_URL}/bookings`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(bookingData)
    })
    .then(response => response.json())
    .then(data => {
        disableFormInputs('bookingForm', false);
        
        if (data.status === 'success') {
            displayConfirmation(data.data);
        } else {
            showMessage('error', `❌ Booking failed: ${Array.isArray(data.message) ? data.message.join('<br>') : data.message}`);
            showStep(3);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        disableFormInputs('bookingForm', false);
        showMessage('error', '❌ Error creating booking');
        showStep(3);
    });
}

/**
 * Display booking confirmation
 * @param {object} booking - Booking data
 */
function displayConfirmation(booking) {
    const confirmationMessage = document.getElementById('confirmationMessage');
    
    const nights = calculateNights(booking.check_in, booking.check_out);
    
    confirmationMessage.innerHTML = `
        <div style="text-align: center; padding: 2rem; background-color: #d5f4e6; border-radius: 8px;">
            <h2 style="color: #0b5345; margin-bottom: 1rem;">✅ Booking Confirmed!</h2>
            <p style="color: #0b5345; font-size: 1.1rem; margin-bottom: 2rem;">
                Your booking has been successfully created.
            </p>
        </div>
        
        <div style="background-color: #ecf0f1; padding: 2rem; border-radius: 8px; margin: 2rem 0;">
            <h3>Booking Details:</h3>
            <p><strong>Booking ID:</strong> #${booking.booking_id}</p>
            <p><strong>Check-in:</strong> ${formatDate(booking.check_in)}</p>
            <p><strong>Check-out:</strong> ${formatDate(booking.check_out)}</p>
            <p><strong>Number of Nights:</strong> ${nights}</p>
            <p><strong>Number of Guests:</strong> ${booking.number_of_guests}</p>
            <p><strong>Total Amount:</strong> <span style="font-size: 1.2rem; color: #3498db; font-weight: bold;">${formatCurrency(booking.total_price)}</span></p>
            <p><strong>Status:</strong> <span style="color: #27ae60; font-weight: bold;">Confirmed</span></p>
        </div>
        
        <p style="text-align: center; color: #7f8c8d; margin: 2rem 0;">
            Please save your booking ID for reference and complete payment through the hotel front desk or online portal.
        </p>
    `;
    
    showStep(4);
}

// ========================================
// INITIALIZATION
// ========================================

/**
 * Initialize booking page
 */
document.addEventListener('DOMContentLoaded', function() {
    const bookingForm = document.getElementById('bookingForm');
    
    if (bookingForm) {
        // Load customers
        loadCustomers();
        
        // Set date constraints
        const today = getMinDate();
        document.getElementById('checkIn').setAttribute('min', today);
        document.getElementById('checkOut').setAttribute('min', today);
        
        // Set default dates
        document.getElementById('checkIn').value = today;
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        document.getElementById('checkOut').value = tomorrow.toISOString().split('T')[0];
        
        // Initialize step indicator
        updateStepIndicator(1);
    }
});
