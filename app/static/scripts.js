// Cart functionality
let currentUserId = 1; // Temporary hardcoded user ID

// Add item to cart
async function addToCart(productId) {
    try {
        const response = await fetch('/cart/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUserId,
                product_id: parseInt(productId),
                quantity: 1
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Update cart count in header
            updateCartCount();
            
            // Show success message with better styling
            showMessage(`${data.message}`, 'success');
            
            // Add visual feedback to the button
            const button = event.target;
            const originalText = button.textContent;
            button.textContent = 'Added!';
            button.style.background = '#28a745';
            
            setTimeout(() => {
                button.textContent = originalText;
                button.style.background = '';
            }, 2000);
        } else {
            showMessage(data.error || 'Error adding to cart', 'error');
        }
    } catch (error) {
        console.error('Error adding to cart:', error);
        showMessage('Network error. Please try again.', 'error');
    }
}

// Update cart count in header
async function updateCartCount() {
    try {
        const response = await fetch(`/cart/${currentUserId}`);
        const data = await response.json();
        
        if (response.ok) {
            const cartCountElement = document.getElementById('cart-count');
            if (cartCountElement) {
                cartCountElement.textContent = data.items.length;
                
                // Add bounce animation
                cartCountElement.style.transform = 'scale(1.3)';
                setTimeout(() => {
                    cartCountElement.style.transform = 'scale(1)';
                }, 200);
            }
        }
    } catch (error) {
        console.error('Error updating cart count:', error);
    }
}

// Update quantity in cart (for + and - buttons)
async function updateCartQuantity(productId, action) {
    try {
        const response = await fetch('/cart/update-quantity', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUserId,
                product_id: parseInt(productId),
                action: action
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Update the quantity display
            const quantityDisplay = document.querySelector(`#cart-item-${productId} .quantity-display`);
            if (quantityDisplay) {
                quantityDisplay.value = data.new_quantity;
            }
            
            // Update the item total
            const itemTotal = document.querySelector(`#cart-item-${productId} .item-total span`);
            if (itemTotal) {
                itemTotal.textContent = `₹${data.item_total}`;
            }
            
            // Update cart total (you might need to recalculate this)
            updateCartTotal();
            
            // If quantity is 0, remove the item
            if (data.new_quantity === 0) {
                const cartItem = document.getElementById(`cart-item-${productId}`);
                if (cartItem) {
                    cartItem.style.opacity = '0';
                    cartItem.style.transform = 'translateX(-100%)';
                    setTimeout(() => {
                        cartItem.remove();
                        // Check if cart is empty
                        checkEmptyCart();
                    }, 300);
                }
            }
            
            // Update cart count
            updateCartCount();
            
            showMessage(data.message || 'Quantity updated', 'success');
        } else {
            showMessage(data.error || 'Error updating quantity', 'error');
        }
    } catch (error) {
        console.error('Error updating quantity:', error);
        showMessage('Network error. Please try again.', 'error');
    }
}

// Remove item from cart
async function removeFromCart(productId) {
    // Add confirmation dialog
    if (!confirm('Are you sure you want to remove this item from your cart?')) {
        return;
    }
    
    try {
        const response = await fetch('/cart/remove', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUserId,
                product_id: parseInt(productId)
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Animate item removal
            const cartItem = document.getElementById(`cart-item-${productId}`);
            if (cartItem) {
                cartItem.style.transition = 'all 0.3s ease';
                cartItem.style.opacity = '0';
                cartItem.style.transform = 'translateX(-100%)';
                
                setTimeout(() => {
                    cartItem.remove();
                    checkEmptyCart();
                }, 300);
            }
            
            updateCartCount();
            updateCartTotal();
            showMessage(data.message, 'success');
        } else {
            showMessage(data.error || 'Error removing from cart', 'error');
        }
    } catch (error) {
        console.error('Error removing from cart:', error);
        showMessage('Network error. Please try again.', 'error');
    }
}

// Update cart total
async function updateCartTotal() {
    try {
        const response = await fetch(`/cart/${currentUserId}`);
        const data = await response.json();
        
        if (response.ok) {
            // Update total amount displays
            const totalElements = document.querySelectorAll('.total-amount');
            totalElements.forEach(element => {
                if (element.textContent.includes('₹')) {
                    element.textContent = `₹${data.total}`;
                }
            });
            
            // Update MRP and discount
            const mrpElement = document.querySelector('.price-row:first-child .price-value');
            const discountElement = document.querySelector('.price-row:nth-child(2) .price-value');
            
            if (mrpElement) {
                mrpElement.textContent = `₹${Math.round(data.total * 1.3)}`;
            }
            if (discountElement) {
                discountElement.textContent = `-₹${Math.round(data.total * 0.3)}`;
            }
        }
    } catch (error) {
        console.error('Error updating cart total:', error);
    }
}

// Check if cart is empty and show empty state
function checkEmptyCart() {
    const cartItems = document.querySelectorAll('.cart-item-card');
    if (cartItems.length === 0) {
        // Redirect to empty cart view or show empty state
        setTimeout(() => {
            window.location.reload();
        }, 500);
    }
}

// Fetch and display cart items (for cart page)
async function fetchCart() {
    try {
        const response = await fetch(`/cart/${currentUserId}`);
        const data = await response.json();
        
        if (response.ok) {
            displayCartItems(data);
        } else {
            console.error('Error fetching cart:', data);
        }
    } catch (error) {
        console.error('Error fetching cart:', error);
    }
}

// Display cart items (for API-driven cart page)
function displayCartItems(cartData) {
    const cartItemsContainer = document.getElementById('cart-items');
    if (!cartItemsContainer) return;

    if (cartData.items.length === 0) {
        cartItemsContainer.innerHTML = `
            <div class="empty-cart">
                <div class="empty-cart-icon">
                    <i class="fas fa-shopping-bag"></i>
                </div>
                <h2 class="empty-cart-title">Hey, it feels so light!</h2>
                <p class="empty-cart-message">
                    There is nothing in your bag. Let's add some items.
                </p>
                <a href="/" class="shop-btn">
                    ADD ITEMS FROM WISHLIST
                </a>
            </div>
        `;
        return;
    }

    let cartHTML = '';
    
    cartData.items.forEach(item => {
        cartHTML += `
            <div class="cart-item-card" id="cart-item-${item.product_id}">
                <div class="d-flex">
                    <div class="flex-shrink-0">
                        <img src="/static/${item.image}" 
                             alt="${item.product_name}" 
                             class="product-image">
                    </div>
                    
                    <div class="product-details">
                        <h3 class="product-title">${item.product_name}</h3>
                        <div class="product-brand">Brand Name</div>
                        
                        <div class="product-price">
                            <span class="current-price">₹${Math.round(item.price)}</span>
                            <span class="original-price">₹${Math.round(item.price * 1.3)}</span>
                            <span class="discount">(23% OFF)</span>
                        </div>
                        
                        <div class="d-flex align-items-center justify-content-between">
                            <div class="d-flex align-items-center gap-3">
                                <div class="quantity-controls">
                                    <button type="button" 
                                            class="quantity-btn decrease-btn" 
                                            onclick="updateCartQuantity(${item.product_id}, 'decrease')"
                                            ${item.quantity <= 1 ? 'disabled' : ''}>
                                        <i class="fas fa-minus"></i>
                                    </button>
                                    <input type="text" 
                                           class="quantity-display" 
                                           value="${item.quantity}" 
                                           readonly>
                                    <button type="button" 
                                            class="quantity-btn increase-btn" 
                                            onclick="updateCartQuantity(${item.product_id}, 'increase')">
                                        <i class="fas fa-plus"></i>
                                    </button>
                                </div>
                                
                                <button class="remove-btn" 
                                        onclick="removeFromCart(${item.product_id})">
                                    <i class="fas fa-trash-alt me-1"></i>Remove
                                </button>
                            </div>
                            
                            <div class="item-total">
                                <span class="fw-bold">₹${Math.round(item.line_total)}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    cartItemsContainer.innerHTML = cartHTML;
}

// Place order functionality
async function placeOrder(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    const orderData = {
        user_id: currentUserId,
        name: formData.get('name'),
        address: formData.get('address')
    };

    try {
        const response = await fetch('/orders', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });

        const data = await response.json();

        if (response.ok) {
            // Redirect to payment page
            window.location.href = `/payment?order_id=${data.id}&amount=${data.total || 0}`;
        } else {
            showMessage(data.error || 'Error placing order', 'error');
        }
    } catch (error) {
        console.error('Error placing order:', error);
        showMessage('Network error. Please try again.', 'error');
    }
}

// Payment functionality
async function makePayment(orderId, amount) {
    try {
        const response = await fetch('/payments', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                order_id: orderId,
                amount: amount
            })
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            showMessage('Payment successful!', 'success');
            // Redirect to success page or home
            setTimeout(() => {
                window.location.href = '/';
            }, 2000);
        } else {
            showMessage('Payment failed. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Error processing payment:', error);
        showMessage('Network error. Please try again.', 'error');
    }
}

// Check payment status (for payment page)
function checkPayment() {
    const urlParams = new URLSearchParams(window.location.search);
    const orderId = urlParams.get('order_id');
    const amount = urlParams.get('amount');
    
    if (orderId && amount) {
        // Auto-process payment for demo purposes
        setTimeout(() => {
            makePayment(orderId, amount);
        }, 1000);
    }
}

// Show message to user with enhanced styling
function showMessage(message, type) {
    // Remove existing messages
    const existingMessage = document.querySelector('.alert');
    if (existingMessage) {
        existingMessage.remove();
    }

    // Create new message element
    const messageDiv = document.createElement('div');
    messageDiv.className = `alert ${type === 'success' ? 'alert-success' : 'alert-danger'} alert-dismissible fade show position-fixed`;
    messageDiv.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    messageDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-triangle'} me-2"></i>
            <span>${message}</span>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert into body
    document.body.appendChild(messageDiv);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        if (messageDiv.parentNode) {
            messageDiv.remove();
        }
    }, 3000);
}

// Initialize cart count on page load
document.addEventListener('DOMContentLoaded', function() {
    updateCartCount();
    
    // Add smooth transitions to cart items
    const cartItems = document.querySelectorAll('.cart-item-card');
    cartItems.forEach(item => {
        item.style.transition = 'all 0.3s ease';
    });
});