/**
 * Hotel Management System - Customer Functions
 * Contains all customer-related JavaScript functions
 */

// ========================================
// CUSTOMER REGISTRATION
// ========================================

/**
 * Register a new customer
 */
function registerCustomer() {
    const form = document.getElementById('customerRegistrationForm');
    if (!form) return;
    
    // Get form values
    const name = document.getElementById('regFullName').value.trim();
    const phone = document.getElementById('regPhone').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const address = document.getElementById('regAddress').value.trim();
    const agreeTerms = document.getElementById('agreeTerms').checked;
    
    // Clear previous messages
    clearMessages('registrationMessages');
    
    // Validation
    const errors = [];
    
    if (!name || name.length < 2) {
        errors.push('Name must be at least 2 characters');
    }
    
    if (!phone || phone.length < 10) {
        errors.push('Phone must be at least 10 digits');
    }
    
    if (!email || !validateEmail(email)) {
        errors.push('Invalid email format');
    }
    
    if (!address || address.length < 10) {
        errors.push('Address must be at least 10 characters');
    }
    
    if (!agreeTerms) {
        errors.push('You must agree to the terms and conditions');
    }
    
    if (errors.length > 0) {
        const errorMessage = '<strong>Please fix the following errors:</strong><br>' + 
                            errors.map(e => `• ${e}`).join('<br>');
        showMessage('error', errorMessage, 'registrationMessages', 0);
        return;
    }
    
    // Disable submit button
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Registering...';
    
    // Send registration request
    fetch(`${API_BASE_URL}/customers`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            name: name,
            phone: phone,
            email: email,
            address: address
        })
    })
    .then(response => response.json())
    .then(data => {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
        
        if (data.status === 'success') {
            // Show success message
            showMessage('success', 
                `✅ <strong>Registration Successful!</strong><br>
                Customer "${name}" has been registered with ID: ${data.data.customer_id}`, 
                'registrationMessages', 0);
            
            // Reset form
            form.reset();
            
            // Clear and reload customers table
            setTimeout(() => {
                loadRegisteredCustomers();
            }, 1000);
        } else {
            // Handle error
            let errorMsg = data.message;
            if (Array.isArray(data.message)) {
                errorMsg = data.message.join('<br>• ');
            }
            showMessage('error', 
                `❌ <strong>Registration Failed:</strong><br>• ${errorMsg}`, 
                'registrationMessages', 0);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
        showMessage('error', 
            '❌ <strong>Error registering customer:</strong><br>' + error.message, 
            'registrationMessages', 0);
    });
}

// ========================================
// CUSTOMER DISPLAY FUNCTIONS
// ========================================

/**
 * Load and display registered customers
 */
function loadRegisteredCustomers() {
    const container = document.getElementById('customersTableContainer');
    if (!container) return;
    
    container.innerHTML = '<div class="loading">Loading customers...</div>';
    
    fetch(`${API_BASE_URL}/customers`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.data && data.data.length > 0) {
                displayCustomersTable(data.data);
            } else {
                container.innerHTML = '<p class="info-message">No customers registered yet</p>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            container.innerHTML = '<p class="error-message">Error loading customers</p>';
        });
}

/**
 * Display customers in a table format
 * @param {array} customers - Array of customer objects
 */
function displayCustomersTable(customers) {
    const container = document.getElementById('customersTableContainer');
    if (!container) return;
    
    // Create table
    const table = document.createElement('table');
    
    // Create table header
    const thead = document.createElement('thead');
    thead.innerHTML = `
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Address</th>
            <th>Registered Date</th>
            <th>Actions</th>
        </tr>
    `;
    table.appendChild(thead);
    
    // Create table body
    const tbody = document.createElement('tbody');
    customers.forEach(customer => {
        const row = document.createElement('tr');
        
        // Format date if available
        let registeredDate = 'N/A';
        if (customer.created_date) {
            registeredDate = formatDate(customer.created_date.split(' ')[0]);
        }
        
        row.innerHTML = `
            <td>#${customer.customer_id}</td>
            <td><strong>${customer.name}</strong></td>
            <td>${customer.email}</td>
            <td>${customer.phone}</td>
            <td>${customer.address}</td>
            <td>${registeredDate}</td>
            <td>
                <a href="booking.html" class="btn btn-primary" style="padding: 0.5rem 1rem; font-size: 0.875rem;">
                    Book Room
                </a>
            </td>
        `;
        tbody.appendChild(row);
    });
    table.appendChild(tbody);
    
    // Clear container and add table
    container.innerHTML = '';
    container.appendChild(table);
    
    // Add summary
    const summary = document.createElement('p');
    summary.style.marginTop = '1rem';
    summary.style.textAlign = 'center';
    summary.style.color = '#7f8c8d';
    summary.textContent = `Total registered customers: ${customers.length}`;
    container.appendChild(summary);
}

// ========================================
// CUSTOMER DETAIL VIEW
// ========================================

/**
 * Get customer details by ID
 * @param {number} customerId - Customer ID
 * @returns {Promise}
 */
async function getCustomerDetails(customerId) {
    try {
        const response = await fetch(`${API_BASE_URL}/customers/${customerId}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error fetching customer details:', error);
        return null;
    }
}

/**
 * Display customer details in modal or page
 * @param {number} customerId - Customer ID
 */
function displayCustomerDetails(customerId) {
    getCustomerDetails(customerId).then(data => {
        if (data && data.status === 'success') {
            const customer = data.data;
            console.log('Customer Details:', customer);
            // You can implement a modal or detail view here
        }
    });
}

// ========================================
// SEARCH FUNCTIONALITY
// ========================================

/**
 * Search customers by name, email, or phone
 * @param {string} searchTerm - Search term
 */
function searchCustomers(searchTerm) {
    if (!searchTerm) {
        loadRegisteredCustomers();
        return;
    }
    
    const container = document.getElementById('customersTableContainer');
    if (!container) return;
    
    fetch(`${API_BASE_URL}/customers`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.data) {
                // Filter customers based on search term
                const filtered = data.data.filter(customer => 
                    customer.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                    customer.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
                    customer.phone.includes(searchTerm)
                );
                
                if (filtered.length > 0) {
                    displayCustomersTable(filtered);
                } else {
                    container.innerHTML = '<p class="info-message">No customers found matching your search</p>';
                }
            }
        })
        .catch(error => {
            console.error('Error:', error);
            container.innerHTML = '<p class="error-message">Error searching customers</p>';
        });
}

// ========================================
// CUSTOMER FORM HELPERS
// ========================================

/**
 * Pre-fill customer form with existing customer data
 * @param {number} customerId - Customer ID
 */
function prefillingCustomerForm(customerId) {
    getCustomerDetails(customerId).then(data => {
        if (data && data.status === 'success') {
            const customer = data.data;
            document.getElementById('regFullName').value = customer.name;
            document.getElementById('regPhone').value = customer.phone;
            document.getElementById('regEmail').value = customer.email;
            document.getElementById('regAddress').value = customer.address;
        }
    });
}

/**
 * Clear customer form
 */
function clearCustomerForm() {
    const form = document.getElementById('customerRegistrationForm');
    if (form) {
        form.reset();
    }
    clearMessages('registrationMessages');
}

// ========================================
// EXPORT FUNCTIONS
// ========================================

/**
 * Export customers data to CSV
 */
function exportCustomersToCSV() {
    fetch(`${API_BASE_URL}/customers`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.data) {
                const customers = data.data;
                
                // Create CSV header
                const headers = ['ID', 'Name', 'Email', 'Phone', 'Address', 'Registered Date'];
                
                // Create CSV rows
                const rows = customers.map(customer => [
                    customer.customer_id,
                    customer.name,
                    customer.email,
                    customer.phone,
                    customer.address,
                    customer.created_date || 'N/A'
                ]);
                
                // Convert to CSV string
                const csvContent = [
                    headers.join(','),
                    ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
                ].join('\n');
                
                // Download CSV file
                downloadFile(csvContent, 'customers.csv', 'text/csv');
            }
        })
        .catch(error => console.error('Error:', error));
}

/**
 * Download file
 * @param {string} content - File content
 * @param {string} filename - File name
 * @param {string} type - File MIME type
 */
function downloadFile(content, filename, type) {
    const element = document.createElement('a');
    element.setAttribute('href', 'data:' + type + ';charset=utf-8,' + encodeURIComponent(content));
    element.setAttribute('download', filename);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

// ========================================
// INITIALIZATION
// ========================================

/**
 * Initialize customer page
 */
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on the customer registration page
    const customerForm = document.getElementById('customerRegistrationForm');
    if (customerForm) {
        // Form submit is already handled by the form's event listener in customer.html
    }

    // Auto-load customers list when the container exists
    if (document.getElementById('customersTableContainer')) {
        loadRegisteredCustomers();
    }
});
