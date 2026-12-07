// API Configuration
const API_BASE = '/api';

// Global variables
let dailyMenu = [];
let cart = {};
let currentOrderId = null;

// 주문 상태 표시 이름 (API 값은 영어 코드 그대로)
const STATUS_LABELS = { RECEIVED: '접수', DELIVERING: '배달 중', DELIVERED: '배달 완료', CANCELED: '취소' };

// DOM Elements
const menuContainer = document.getElementById('menu-container');
const cartItems = document.getElementById('cart-items');
const totalItems = document.getElementById('total-items');
const customerName = document.getElementById('customer-name');
const placeOrderBtn = document.getElementById('place-order-btn');
const lookupOrderBtn = document.getElementById('lookup-order-btn');
const orderIdInput = document.getElementById('order-id');
const orderDetails = document.getElementById('order-details');
const notification = document.getElementById('notification');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initTheme();
    loadDailyMenu();
    setupEventListeners();
    updateCartDisplay();
});

// Theme toggle
function initTheme() {
    const saved = localStorage.getItem('theme');
    if (saved === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
        document.getElementById('theme-toggle').textContent = '☀️';
    }
}

function toggleTheme() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    if (isDark) {
        document.documentElement.removeAttribute('data-theme');
        document.getElementById('theme-toggle').textContent = '🌙';
        localStorage.setItem('theme', 'light');
    } else {
        document.documentElement.setAttribute('data-theme', 'dark');
        document.getElementById('theme-toggle').textContent = '☀️';
        localStorage.setItem('theme', 'dark');
    }
}

// Setup event listeners
function setupEventListeners() {
    placeOrderBtn.addEventListener('click', handlePlaceOrder);
    lookupOrderBtn.addEventListener('click', handleLookupOrder);
    customerName.addEventListener('input', updateOrderButton);
    document.getElementById('theme-toggle').addEventListener('click', toggleTheme);
    
    // Allow Enter key to lookup orders
    orderIdInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleLookupOrder();
        }
    });
}

// Load daily menu from API
async function loadDailyMenu() {
    try {
        const response = await fetch(`${API_BASE}/daily-menu`);
        const data = await response.json();
        
        if (data.success) {
            dailyMenu = data.data;
            renderMenu();
        } else {
            showNotification('메뉴를 불러오지 못했습니다', 'error');
        }
    } catch (error) {
        console.error('Error loading menu:', error);
        showNotification('메뉴를 불러오는 중 오류가 발생했습니다', 'error');
    }
}

// Render menu items
function renderMenu() {
    menuContainer.innerHTML = '';
    
    dailyMenu.forEach((item, index) => {
        const menuItemDiv = document.createElement('div');
        menuItemDiv.className = 'menu-item';
        menuItemDiv.innerHTML = `
            <img src="${item.imageUrl}" alt="${item.name}" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDMwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIzMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjZjhmOWZhIi8+Cjx0ZXh0IHg9IjE1MCIgeT0iMTAwIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjNjY2IiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSIxNCI+8J+NlSDtlLzsnpAg7J2066+47KeAPC90ZXh0Pgo8L3N2Zz4='">
            <h3>${item.name}</h3>
            <p>${item.description}</p>
            <div class="quantity-controls">
                <div class="quantity-selector">
                    <button class="quantity-btn" onclick="updateQuantity('${item.name}', -1)">−</button>
                    <span class="quantity-display" id="qty-${index}">${cart[item.name] || 0}</span>
                    <button class="quantity-btn" onclick="updateQuantity('${item.name}', 1)">+</button>
                </div>
            </div>
        `;
        menuContainer.appendChild(menuItemDiv);
    });
}

// Update item quantity in cart
function updateQuantity(itemName, change) {
    if (!cart[itemName]) {
        cart[itemName] = 0;
    }
    
    cart[itemName] += change;
    
    if (cart[itemName] <= 0) {
        delete cart[itemName];
    }
    
    updateCartDisplay();
    renderMenu(); // Re-render to update quantity displays
    updateOrderButton();
}

// Update cart display
function updateCartDisplay() {
    const cartItemsArray = Object.entries(cart);
    
    if (cartItemsArray.length === 0) {
        cartItems.innerHTML = '<p class="empty-cart">장바구니가 비어 있습니다</p>';
        totalItems.textContent = '0';
        return;
    }
    
    cartItems.innerHTML = cartItemsArray.map(([name, quantity]) => `
        <div class="cart-item">
            <div>
                <div class="cart-item-name">${name}</div>
                <div class="cart-item-quantity">수량: ${quantity}</div>
            </div>
            <button class="remove-item-btn" onclick="removeFromCart('${name}')">빼기</button>
        </div>
    `).join('');
    
    const total = cartItemsArray.reduce((sum, [name, quantity]) => sum + quantity, 0);
    totalItems.textContent = total;
}

// Remove item from cart
function removeFromCart(itemName) {
    delete cart[itemName];
    updateCartDisplay();
    renderMenu();
    updateOrderButton();
}

// Update order button state
function updateOrderButton() {
    const hasItems = Object.keys(cart).length > 0;
    const hasName = customerName.value.trim().length > 0;
    placeOrderBtn.disabled = !(hasItems && hasName);
}

// Handle place order
async function handlePlaceOrder() {
    const name = customerName.value.trim();
    
    if (!name) {
        showNotification('이름을 입력하세요', 'error');
        return;
    }
    
    if (Object.keys(cart).length === 0) {
        showNotification('장바구니에 피자를 담아 주세요', 'error');
        return;
    }
    
    // Convert cart to API format
    const contents = Object.entries(cart).map(([name, quantity]) => ({
        name: name,
        quantity: quantity
    }));
    
    const orderData = {
        sender: name,
        contents: contents
    };
    
    try {
        const response = await fetch(`${API_BASE}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(orderData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification(`주문이 접수되었습니다! 주문 번호: ${data.data.id}`, 'success');
            
            // Clear the cart and form
            cart = {};
            customerName.value = '';
            updateCartDisplay();
            renderMenu();
            updateOrderButton();
            
            // Show the order details
            currentOrderId = data.data.id;
            orderIdInput.value = data.data.id;
            displayOrderDetails(data.data);
        } else {
            showNotification(`주문하지 못했습니다: ${data.message}`, 'error');
        }
    } catch (error) {
        console.error('Error placing order:', error);
        showNotification('주문 중 오류가 발생했습니다', 'error');
    }
}

// Handle order lookup
async function handleLookupOrder() {
    const orderId = orderIdInput.value.trim();
    
    if (!orderId) {
        showNotification('주문 번호를 입력하세요', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/orders/${orderId}`);
        const data = await response.json();
        
        if (data.success) {
            displayOrderDetails(data.data);
            showNotification('주문을 찾았습니다', 'success');
        } else {
            orderDetails.style.display = 'none';
            showNotification(`주문을 찾지 못했습니다: ${data.message}`, 'error');
        }
    } catch (error) {
        console.error('Error looking up order:', error);
        orderDetails.style.display = 'none';
        showNotification('주문 조회 중 오류가 발생했습니다', 'error');
    }
}

// Display order details
function displayOrderDetails(order) {
    const statusClass = `status-${order.status.toLowerCase()}`;
    
    orderDetails.innerHTML = `
        <div class="order-info">
            <div class="order-info-item">
                <div class="order-info-label">주문 번호</div>
                <div class="order-info-value">${order.id}</div>
            </div>
            <div class="order-info-item">
                <div class="order-info-label">주문자</div>
                <div class="order-info-value">${order.sender}</div>
            </div>
            <div class="order-info-item">
                <div class="order-info-label">상태</div>
                <div class="order-info-value">
                    <span class="status-badge ${statusClass}">${STATUS_LABELS[order.status] || order.status}</span>
                </div>
            </div>
        </div>
        
        <div class="order-contents">
            <h4>주문 품목</h4>
            ${order.contents.map(item => `
                <div class="content-item">
                    <span>${item.name}</span>
                    <span><strong>×${item.quantity}</strong></span>
                </div>
            `).join('')}
        </div>
        
        ${order.status === 'RECEIVED' ? `
            <div style="margin-top: 1rem;">
                <button class="btn-secondary" onclick="updateOrderStatus('${order.id}', 'DELIVERING')">
                    배달 시작
                </button>
                <button class="btn-secondary" onclick="updateOrderStatus('${order.id}', 'CANCELED')" 
                        style="background: #dc3545; margin-left: 0.5rem;">
                    주문 취소
                </button>
            </div>
        ` : ''}
        
        ${order.status === 'DELIVERING' ? `
            <div style="margin-top: 1rem;">
                <button class="btn-secondary" onclick="updateOrderStatus('${order.id}', 'DELIVERED')" 
                        style="background: #28a745;">
                    배달 완료
                </button>
            </div>
        ` : ''}
    `;
    
    orderDetails.style.display = 'block';
}

// Update order status
async function updateOrderStatus(orderId, newStatus) {
    try {
        const response = await fetch(`${API_BASE}/orders/${orderId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ status: newStatus })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayOrderDetails(data.data);
            showNotification(`주문 상태를 ${STATUS_LABELS[newStatus] || newStatus}(으)로 바꿨습니다`, 'success');
        } else {
            showNotification(`주문을 수정하지 못했습니다: ${data.message}`, 'error');
        }
    } catch (error) {
        console.error('Error updating order:', error);
        showNotification('주문 상태를 바꾸는 중 오류가 발생했습니다', 'error');
    }
}

// Show notification
function showNotification(message, type = 'success') {
    notification.textContent = message;
    notification.className = `notification ${type}`;
    notification.classList.add('show');
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}

// Utility functions for global access
window.updateQuantity = updateQuantity;
window.removeFromCart = removeFromCart;
window.updateOrderStatus = updateOrderStatus;