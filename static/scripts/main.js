function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function showToast(type, message, duration = 3000) {
    const toastContainer = document.getElementById('toast-container');

    const toast = document.createElement('div');
    toast.classList.add('toast', type);

    const toastMessage = document.createElement('span');
    toastMessage.classList.add('toast-message');
    toastMessage.textContent = message;
    toast.appendChild(toastMessage);

    const closeButton = document.createElement('button');
    closeButton.classList.add('toast-close-btn');
    closeButton.textContent = '×';
    closeButton.onclick = () => removeToast(toast);
    toast.appendChild(closeButton);

    toastContainer.appendChild(toast);

    // Show the toast
    setTimeout(() => {
        toast.classList.add('show');
    }, 10); // Small delay to allow CSS transition

    // Automatically remove the toast after 'duration'
    const timeoutId = setTimeout(() => {
        removeToast(toast);
    }, duration);

    // Store timeoutId on the toast element for potential clearing
    toast.dataset.timeoutId = timeoutId;
}

function removeToast(toastElement) {
    clearTimeout(toastElement.dataset.timeoutId); // Clear the auto-remove timeout
    toastElement.classList.remove('show');
    // Remove from DOM after transition
    toastElement.addEventListener('transitionend', () => {
        toastElement.remove();
    }, { once: true });
}