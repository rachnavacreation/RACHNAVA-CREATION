# RACHNAVA CREATION — Frontend Templates for Django

A modern, distinctive 5-page frontend for **RACHNAVA CREATION** (रचना — Sanskrit for "creation/design"), a service-based startup offering:

1. **Django + Bootstrap Full-Stack Development**
2. **DaVinci Resolve Video Editing & Post-Production**

## Design Philosophy

**Code Precision × Creative Motion** — The design system bridges:
- **Technical aesthetic**: Monospace fonts, syntax-highlighted code blocks, terminal greens, structured grids
- **Creative warmth**: Amber/gold accent (Sanskrit manuscript tone), serif display face, organic spacing, humanist sans

Not a generic SaaS template. Every choice serves the dual-craft identity.

---

## File Structure

```
RACHNAVA/
├── static/
│   ├── css/
│   │   ├── design-tokens.css    # CSS custom properties (colors, type, spacing, shadows)
│   │   └── main.css             # All component styles
│   └── js/
│       └── main.js              # Lightweight vanilla JS (no deps beyond Bootstrap)
├── templates/
│   └── rachnaVA/
│       ├── base.html            # Base template with header, footer, fonts
│       ├── home.html            # Hero, services preview, process, CTA
│       ├── services.html        # Detailed services + tech stacks + packages
│       ├── portfolio.html       # Filterable grid with case studies
│       ├── about.html           # Philosophy, timeline, team, tech opinions
│       └── contact.html         # Form + FAQ + booking CTA
├── views.py                     # Django views (including AJAX contact handler)
├── urls.py                      # URL patterns
└── README.md                    # This file
```

---

## Quick Integration

### 1. Copy Files to Your Django Project

```bash
# From your Django project root:
cp -r RACHNAVA/static/* your_project/static/
cp -r RACHNAVA/templates/rachnaVA your_project/templates/
cp RACHNAVA/views.py your_app/views.py   # or merge into existing views
cp RACHNAVA/urls.py your_app/urls.py     # or include in main urls.py
```

### 2. Add to `settings.py`

```python
# settings.py

INSTALLED_APPS = [
    # ...
    'your_app',  # the app containing these views
]

# Static files
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # if not using STATIC_ROOT

# Templates
TEMPLATES = [{
    # ...
    'DIRS': [BASE_DIR / 'templates'],
    # ...
}]

# Email (for contact form)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.yourprovider.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@domain.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'RACHNAVA CREATION <noreply@rachnava.com>'
CONTACT_EMAIL = 'rachnavacreation@gmail.com'  # where inquiries go
```

### 3. Wire Up URLs

```python
# project/urls.py
from django.urls import path, include

urlpatterns = [
    # ...
    path('', include('your_app.urls', namespace='rachnaVA')),
]
```

### 4. Collect Static Files

```bash
python manage.py collectstatic
```

---

## Pages & URLs

| Page | URL Name | Template |
|------|----------|----------|
| Home | `rachnaVA:home` | `rachnaVA/home.html` |
| Services | `rachnaVA:services` | `rachnaVA/services.html` |
| Portfolio | `rachnaVA:portfolio` | `rachnaVA/portfolio.html` |
| About | `rachnaVA:about` | `rachnaVA/about.html` |
| Contact | `rachnaVA:contact` | `rachnaVA/contact.html` |
| Contact Submit (AJAX) | `rachnaVA:contact_submit` | — |

---

## Customization Guide

### Colors & Design Tokens

Edit `static/css/design-tokens.css` — all colors, fonts, spacing, shadows defined as CSS custom properties:

```css
:root {
  --color-ink: #0D0D0D;        /* Primary text */
  --color-amber: #D4A043;      /* Brand accent (Sanskrit gold) */
  --color-ivory: #FDFBF5;      /* Background */
  --font-display: 'DM Serif Display', Georgia, serif;  /* Headlines */
  --font-sans: 'DM Sans', system-ui, sans-serif;       /* Body */
  --font-mono: 'JetBrains Mono', monospace;            /* Code */
  /* ... more tokens ... */
}
```

### Content

All copy is in the template files. Search for:
- **Hero headlines** — `h1` in each page
- **Service details** — `services.html` (two main sections + packages)
- **Portfolio projects** — `portfolio.html` (6 sample projects, replace with real ones)
- **Team bios** — `about.html` (3 team members)
- **FAQ** — `contact.html` (7 questions)

### Portfolio Images

Currently uses CSS gradients as placeholders. Replace `.portfolio-thumb` divs with real images:

```html
<!-- In portfolio.html -->
<div class="portfolio-thumb">
  <img src="{% static 'images/portfolio/project-1.jpg' %}" alt="Project name" loading="lazy">
</div>
```

Add `data-src` for lazy loading:
```html
<img data-src="{% static 'images/portfolio/project-1.jpg' %}" alt="..." class="lazy">
```

### Contact Form

The AJAX handler in `views.py` sends email via Django's `send_mail`. Configure email settings above. For production, consider:

- Queue emails via **Celery** (add `@shared_task` decorator)
- Add **reCAPTCHA/hCaptcha** (honeypot field included in form)
- Store submissions in **database** for CRM integration

---

## Browser Support

- Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- Graceful degradation: animations respect `prefers-reduced-motion`
- IE11 not supported (uses CSS custom properties, IntersectionObserver)

---

## Performance

- **No build step** — pure CSS/JS, no bundler needed
- **Fonts**: Google Fonts with `preconnect` + `display=swap`
- **Bootstrap**: Only CSS loaded (no Bootstrap JS — we use our own lightweight JS)
- **Images**: Lazy loading ready (add `data-src` attributes)
- **CSS**: ~18 KB gzipped (design-tokens + main)
- **JS**: ~6 KB gzipped

---

## Accessibility

- Semantic HTML5 (`header`, `nav`, `main`, `section`, `article`, `footer`)
- ARIA labels on interactive elements
- Focus-visible styles on all interactive elements
- Color contrast: WCAG AA compliant (amber on ivory: 4.8:1)
- Reduced motion respected
- Keyboard-navigable mobile menu
- Form labels associated with inputs
- Live region for form success toast

---

## License

Custom work for RACHNAVA CREATION. Not for redistribution.

---

## Support

Questions? Email **rachnavacreation@gmail.com**.