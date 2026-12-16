/* ==========================================================================
   RACHNAVA CREATION — Main JavaScript
   Lightweight, no dependencies beyond Bootstrap
   ========================================================================== */

(function() {
  'use strict';

  // ==========================================================================
  // Mobile Navigation Toggle
  // ==========================================================================
  function initMobileNav() {
    const btn = document.getElementById('mobileMenuBtn');
    const nav = document.getElementById('mainNav');

    if (!btn || !nav) return;

    function setOpen(open) {
      nav.classList.toggle('open', open);
      btn.classList.toggle('active', open);
      btn.setAttribute('aria-expanded', open);
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }

    btn.addEventListener('click', function() {
      setOpen(!nav.classList.contains('open'));
    });

    // Close on link/button click inside the menu
    nav.querySelectorAll('.nav-link, .nav-cta .btn').forEach(function(link) {
      link.addEventListener('click', function() {
        setOpen(false);
      });
    });

    // Close on escape
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        setOpen(false);
        btn.focus();
      }
    });
  }

  // ==========================================================================
  // Scroll Spy / Active Nav Highlight
  // ==========================================================================
  function initScrollSpy() {
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-link[href^="#"]');

    if (!sections.length || !navLinks.length) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute('id');
            navLinks.forEach(link => {
              link.classList.toggle('active', link.getAttribute('href') === `#${id}`);
            });
          }
        });
      },
      { rootMargin: '-50% 0px -50% 0px', threshold: 0 }
    );

    sections.forEach(section => observer.observe(section));
  }

  // ==========================================================================
  // Smooth Scroll for Anchor Links
  // ==========================================================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function(e) {
        const targetId = this.getAttribute('href');
        if (targetId === '#') return;

        const target = document.querySelector(targetId);
        if (target) {
          e.preventDefault();
          const targetPosition = target.getBoundingClientRect().top + window.pageYOffset;

          window.scrollTo({ top: targetPosition, behavior: 'smooth' });
        }
      });
    });
  }

  // ==========================================================================
  // Header Shadow on Scroll
  // ==========================================================================
  function initHeaderScroll() {
    const header = document.querySelector('.site-header');
    if (!header) return;

    let lastScroll = 0;
    const threshold = 20;

    window.addEventListener('scroll', function() {
      const currentScroll = window.pageYOffset;

      if (currentScroll > threshold) {
        header.style.boxShadow = 'var(--shadow-md)';
      } else {
        header.style.boxShadow = 'none';
      }

      lastScroll = currentScroll;
    }, { passive: true });
  }

  // Portfolio filter is handled by the portfolio page's own script
  // (templates/rachnaVA/portfolio.html) — do not duplicate it here.

  // ==========================================================================
  // Lazy Load Images (for portfolio thumbnails when real images added)
  // ==========================================================================
  function initLazyLoad() {
    if (!('IntersectionObserver' in window)) return;

    const lazyImages = document.querySelectorAll('img[data-src]');
    if (!lazyImages.length) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const img = entry.target;
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
            img.classList.add('loaded');
            observer.unobserve(img);
          }
        });
      },
      { rootMargin: '50px', threshold: 0.01 }
    );

    lazyImages.forEach(img => observer.observe(img));
  }

  // ==========================================================================
  // Copy Code Blocks
  // ==========================================================================
  function initCodeCopy() {
    document.querySelectorAll('pre code').forEach(block => {
      if (block.parentElement.querySelector('.copy-btn')) return;

      const btn = document.createElement('button');
      btn.className = 'copy-btn';
      btn.type = 'button';
      btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>';
      btn.style.cssText = `
        position: absolute; top: var(--space-3); right: var(--space-3);
        background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);
        border-radius: var(--radius-sharp); padding: var(--space-1) var(--space-2);
        color: #9CA3AF; cursor: pointer; opacity: 0; transition: opacity var(--transition-fast);
        display: flex; align-items: center; justify-content: center;
      `;

      const pre = block.parentElement;
      pre.style.position = 'relative';
      pre.appendChild(btn);

      pre.addEventListener('mouseenter', () => btn.style.opacity = '1');
      pre.addEventListener('mouseleave', () => btn.style.opacity = '0');

      btn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(block.textContent);
          btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--color-terminal-green)" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
          btn.style.color = 'var(--color-terminal-green)';
          setTimeout(() => {
            btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>';
            btn.style.color = '#9CA3AF';
          }, 1500);
        } catch (err) {
          console.error('Copy failed:', err);
        }
      });
    });
  }

  // ==========================================================================
  // CTA Buttons (button elements that navigate via data-nav-url)
  // ==========================================================================
  function initNavButtons() {
    document.querySelectorAll('[data-nav-url]').forEach(function(el) {
      el.addEventListener('click', function() {
        const url = el.getAttribute('data-nav-url');
        if (!url) return;
        if (el.hasAttribute('data-nav-external')) {
          window.open(url, '_blank', 'noopener');
        } else {
          window.location.href = url;
        }
      });
    });
  }

  // ==========================================================================
  // Animated Stat Counters (values rendered server-side via data-count)
  // ==========================================================================
  function initStatCounters() {
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.querySelectorAll('[data-count]').forEach(function(el) {
      const target = parseInt(el.getAttribute('data-count'), 10) || 0;
      if (target <= 0 || reduceMotion) {
        el.textContent = target;
        return;
      }
      const duration = 1200;
      const start = performance.now();
      function tick(now) {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(target * eased);
        if (progress < 1) requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
    });
  }

  // ==========================================================================
  // Initialize All
  // ==========================================================================
  document.addEventListener('DOMContentLoaded', function() {
    initMobileNav();
    initScrollSpy();
    initSmoothScroll();
    initHeaderScroll();
    initLazyLoad();
    initCodeCopy();
    initNavButtons();
    initStatCounters();
  });
})();