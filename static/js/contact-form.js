/* ==========================================================================
   RACHNAVA CREATION — Contact Form Handler
   Moved from inline script for CSP compatibility
   ========================================================================== */

(function() {
  'use strict';

  document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('contactForm');
    const successToast = document.getElementById('formSuccess');

    if (!form) return;

    form.addEventListener('submit', async function(e) {
      e.preventDefault();

      const submitBtn = form.querySelector('button[type="submit"]');
      const originalText = submitBtn.textContent;
      submitBtn.textContent = 'Sending...';
      submitBtn.disabled = true;

      const formData = new FormData(form);

      try {
        const response = await fetch(form.action, {
          method: 'POST',
          body: formData,
          headers: {
            'X-CSRFToken': formData.get('csrfmiddlewaretoken'),
            'X-Requested-With': 'XMLHttpRequest'
          }
        });

        if (response.ok) {
          form.reset();
          // Clear validation classes
          form.querySelectorAll('.is-valid, .is-invalid').forEach(el => {
            el.classList.remove('is-valid', 'is-invalid');
          });
          if (successToast) {
            successToast.style.display = 'flex';
            setTimeout(() => {
              successToast.style.display = 'none';
            }, 5000);
          }
        } else {
          const data = await response.json().catch(() => ({}));
          showError(data.error || 'Something went wrong. Please try again.');
        }
      } catch (err) {
        console.error('Contact form error:', err);
        showError('Network error. Please check your connection and try again.');
      } finally {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
      }
    });

    function showError(message) {
      // Use custom toast instead of alert() for better UX
      const existingToast = document.getElementById('formError');
      if (existingToast) existingToast.remove();

      const toast = document.createElement('div');
      toast.id = 'formError';
      toast.className = 'toast toast-error';
      toast.role = 'alert';
      toast.ariaLive = 'assertive';
      toast.innerHTML = `
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/>
          <line x1="15" y1="9" x2="9" y2="15"/>
          <line x1="9" y1="9" x2="15" y2="15"/>
        </svg>
        <span>${escapeHtml(message)}</span>
      `;
      document.body.appendChild(toast);

      // Trigger reflow for animation
      toast.offsetHeight;
      toast.style.display = 'flex';

      setTimeout(() => {
        toast.style.display = 'none';
        setTimeout(() => toast.remove(), 300);
      }, 5000);
    }

    function escapeHtml(text) {
      const div = document.createElement('div');
      div.textContent = text;
      return div.innerHTML;
    }

    // Real-time validation feedback
    form.querySelectorAll('input, select, textarea').forEach(field => {
      field.addEventListener('blur', function() {
        if (this.checkValidity()) {
          this.classList.remove('is-invalid');
          this.classList.add('is-valid');
        } else {
          this.classList.remove('is-valid');
          this.classList.add('is-invalid');
        }
      });
    });
  });
})();