/**
 * Funciones JavaScript compartidas para el sistema
 * Notificaciones, validación, utilidades comunes
 */

// ========================================
// NOTIFICACIÓN TOAST
// ========================================
class Toast {
    constructor() {
        this.container = this.getOrCreateContainer();
    }

    getOrCreateContainer() {
        let container = document.querySelector('.toast-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
        return container;
    }

    show(message, type = 'info', duration = 5000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: '✓',
            error: '✕',
            warning: '⚠',
            info: 'ℹ'
        };

        toast.innerHTML = `
            <span class="toast-icon">${icons[type] || 'ℹ'}</span>
            <div class="toast-content">
                <p class="toast-message">${message}</p>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">×</button>
        `;

        this.container.appendChild(toast);

        if (duration) {
            setTimeout(() => {
                toast.remove();
            }, duration);
        }

        return toast;
    }

    success(message, duration) {
        return this.show(message, 'success', duration);
    }

    error(message, duration) {
        return this.show(message, 'error', duration);
    }

    warning(message, duration) {
        return this.show(message, 'warning', duration);
    }

    info(message, duration) {
        return this.show(message, 'info', duration);
    }
}

// Instancia global
const toast = new Toast();

// ========================================
// VALIDACIÓN DE FORMULARIOS
// ========================================
class FormValidator {
    static validateEmail(email) {
        const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return regex.test(email);
    }

    static validatePassword(password) {
        return password.length >= 8;
    }

    static validatePasswordStrength(password) {
        let strength = 0;
        if (password.length >= 8) strength++;
        if (password.length >= 12) strength++;
        if (/[a-z]/.test(password)) strength++;
        if (/[A-Z]/.test(password)) strength++;
        if (/[0-9]/.test(password)) strength++;
        if (/[^a-zA-Z0-9]/.test(password)) strength++;
        return strength;
    }

    static validateUsername(username) {
        return username.length >= 3 && /^[a-zA-Z0-9_-]+$/.test(username);
    }

    static validatePhone(phone) {
        const regex = /^[\d\s\-\+\(\)]{10,}$/;
        return regex.test(phone);
    }

    static validateURL(url) {
        try {
            new URL(url);
            return true;
        } catch {
            return false;
        }
    }
}

// ========================================
// ALMACENAMIENTO LOCAL
// ========================================
class LocalStorage {
    static set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
            return true;
        } catch (e) {
            console.error('Error saving to localStorage:', e);
            return false;
        }
    }

    static get(key) {
        try {
            const value = localStorage.getItem(key);
            return value ? JSON.parse(value) : null;
        } catch (e) {
            console.error('Error reading from localStorage:', e);
            return null;
        }
    }

    static remove(key) {
        try {
            localStorage.removeItem(key);
            return true;
        } catch (e) {
            console.error('Error removing from localStorage:', e);
            return false;
        }
    }

    static clear() {
        try {
            localStorage.clear();
            return true;
        } catch (e) {
            console.error('Error clearing localStorage:', e);
            return false;
        }
    }
}

// ========================================
// CLIENTE API
// ========================================
class APIClient {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
        this.token = LocalStorage.get('access_token');
    }

    setToken(token) {
        this.token = token;
        LocalStorage.set('access_token', token);
    }

    getHeaders(customHeaders = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...customHeaders
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        return headers;
    }

    async request(endpoint, options = {}) {
        const url = endpoint.startsWith('http') ? endpoint : `${this.baseURL}${endpoint}`;
        
        const defaultOptions = {
            method: 'GET',
            headers: this.getHeaders(options.headers || {})
        };

        if (options.body) {
            defaultOptions.body = JSON.stringify(options.body);
        }

        try {
            const response = await fetch(url, { ...defaultOptions, ...options });

            if (response.status === 401) {
                // Token expirado
                LocalStorage.clear();
                window.location.href = '/';
                return null;
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || data.message || 'Error en la solicitud');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    async post(endpoint, body) {
        return this.request(endpoint, { method: 'POST', body });
    }

    async put(endpoint, body) {
        return this.request(endpoint, { method: 'PUT', body });
    }

    async patch(endpoint, body) {
        return this.request(endpoint, { method: 'PATCH', body });
    }

    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }
}

// Instancia global
const api = new APIClient();

// ========================================
// UTILIDADES
// ========================================
class Utils {
    static formatDate(date, locale = 'es-MX') {
        return new Date(date).toLocaleDateString(locale);
    }

    static formatDateTime(date, locale = 'es-MX') {
        return new Date(date).toLocaleString(locale);
    }

    static formatTime(date, locale = 'es-MX') {
        return new Date(date).toLocaleTimeString(locale);
    }

    static getRelativeTime(date) {
        const now = new Date();
        const past = new Date(date);
        const seconds = Math.floor((now - past) / 1000);

        const intervals = {
            year: 31536000,
            month: 2592000,
            week: 604800,
            day: 86400,
            hour: 3600,
            minute: 60
        };

        for (const [key, value] of Object.entries(intervals)) {
            const interval = Math.floor(seconds / value);
            if (interval >= 1) {
                return `Hace ${interval} ${key}${interval > 1 ? 's' : ''}`;
            }
        }

        return 'Justo ahora';
    }

    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    static throttle(func, limit) {
        let inThrottle;
        return function(...args) {
            if (!inThrottle) {
                func.apply(this, args);
                inThrottle = true;
                setTimeout(() => (inThrottle = false), limit);
            }
        };
    }

    static copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            toast.success('Copiado al portapapeles');
        }).catch(() => {
            toast.error('Error al copiar');
        });
    }

    static generateUUID() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }
}

// ========================================
// MODAL
// ========================================
class Modal {
    constructor(title, content, buttons = []) {
        this.title = title;
        this.content = content;
        this.buttons = buttons;
    }

    show() {
        const overlay = document.createElement('div');
        overlay.className = 'modal-overlay';

        const modal = document.createElement('div');
        modal.className = 'modal';

        let html = `
            <div class="modal-header">
                <h2 class="modal-title">${this.title}</h2>
            </div>
            <div class="modal-body">
                ${this.content}
            </div>
        `;

        if (this.buttons.length > 0) {
            html += '<div class="modal-footer">';
            this.buttons.forEach(btn => {
                html += `<button class="btn ${btn.className}" onclick="${btn.onclick}">${btn.text}</button>`;
            });
            html += '</div>';
        }

        modal.innerHTML = html;
        overlay.appendChild(modal);
        document.body.appendChild(overlay);

        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                overlay.remove();
            }
        });

        return overlay;
    }
}

// ========================================
// VALIDACIÓN EN TIEMPO REAL
// ========================================
function setupRealtimeValidation(formId) {
    const form = document.getElementById(formId);
    if (!form) return;

    form.querySelectorAll('input, textarea').forEach(field => {
        field.addEventListener('blur', () => {
            validateField(field);
        });
    });
}

function validateField(field) {
    const type = field.type;
    const value = field.value.trim();
    const name = field.name || field.id;

    let isValid = true;
    let message = '';

    if (type === 'email') {
        isValid = FormValidator.validateEmail(value);
        message = 'Correo electrónico inválido';
    } else if (name.includes('password') || name.includes('contraseña')) {
        isValid = FormValidator.validatePassword(value);
        message = 'La contraseña debe tener al menos 8 caracteres';
    } else if (name.includes('username') || name.includes('usuario')) {
        isValid = FormValidator.validateUsername(value);
        message = 'El usuario debe tener al menos 3 caracteres';
    } else if (type === 'tel' || name.includes('phone')) {
        isValid = FormValidator.validatePhone(value);
        message = 'Teléfono inválido';
    }

    // Agregar clase de validación
    if (value) {
        field.classList.toggle('is-invalid', !isValid);
        field.classList.toggle('is-valid', isValid);
    } else {
        field.classList.remove('is-invalid', 'is-valid');
    }

    return isValid;
}

// ========================================
// EXPORTAR PARA USO EN OTROS ARCHIVOS
// ========================================
// Los objetos ya están disponibles globalmente:
// toast, api, FormValidator, LocalStorage, Utils, Modal
