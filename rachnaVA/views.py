"""
RACHNAVA CREATION — Django Views (Security Hardened)
"""

from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.conf import settings
from django.utils.html import escape
import json
import logging
import re

from .models import SiteStats

logger = logging.getLogger(__name__)
security_logger = logging.getLogger('rachnaVA.security')


def _get_client_ip(request):
    """Extract client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


def _sanitize_header_value(value):
    """
    Sanitize value for use in email headers.
    Removes newlines and other characters that could enable header injection.
    """
    if not value:
        return ''
    # Remove all newline characters and carriage returns
    sanitized = str(value).replace('\n', ' ').replace('\r', ' ').replace('\x00', '')
    # Limit length
    return sanitized[:200]


def _sanitize_email_body_value(value):
    """
    Sanitize value for use in email body.
    Allows newlines but removes null bytes and limits length.
    """
    if not value:
        return ''
    sanitized = str(value).replace('\x00', '')
    return sanitized[:5000]


def _validate_email(email):
    """Basic email validation."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def home(request):
    """Home page view."""
    zero_stats = {
        'projects_delivered': 0,
        'industries_served': 0,
        'client_retention': 0,
        'post_launch_support_days': 0,
    }
    try:
        site_stats = SiteStats.load()
        stats = {
            'projects_delivered': site_stats.projects_delivered,
            'industries_served': site_stats.industries_served,
            'client_retention': site_stats.client_retention,
            'post_launch_support_days': site_stats.post_launch_support_days,
        }
    except Exception:
        stats = zero_stats
    return render(request, 'rachnaVA/home.html', {'stats': stats})


def services(request):
    """Services page view."""
    return render(request, 'rachnaVA/services.html')


def portfolio(request):
    """Portfolio page view."""
    return render(request, 'rachnaVA/portfolio.html')


def about(request):
    """About page view."""
    return render(request, 'rachnaVA/about.html')


def contact(request):
    """Contact page view."""
    return render(request, 'rachnaVA/contact.html')


@csrf_protect
@require_http_methods(["POST"])
def contact_submit(request):
    """
    Handle contact form submission via AJAX.
    Returns JSON response for frontend handling.
    Security features:
    - CSRF protection (no @csrf_exempt)
    - Rate limiting (via middleware)
    - Honeypot field validation
    - Input allowlist validation
    - Email header injection prevention
    - Structured security logging
    """
    client_ip = _get_client_ip(request)

    try:
        # Parse form data
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = request.POST.dict()

        # Honeypot field check (must be empty)
        honeypot_value = data.get('website', '').strip()
        if honeypot_value:
            security_logger.warning(
                'Contact form honeypot triggered',
                extra={
                    'ip': client_ip,
                    'honeypot_value': honeypot_value[:50],
                    'user_agent': request.META.get('HTTP_USER_AGENT', '')[:200],
                }
            )
            # Return success to not reveal honeypot existence
            return JsonResponse({'success': True})

        # Allowlist validation - only accept known fields
        allowed_fields = {'name', 'email', 'service', 'budget', 'timeline', 'message', 'website', 'csrfmiddlewaretoken'}
        submitted_fields = set(data.keys())
        unexpected_fields = submitted_fields - allowed_fields
        if unexpected_fields:
            security_logger.warning(
                'Contact form unexpected fields',
                extra={
                    'ip': client_ip,
                    'unexpected_fields': list(unexpected_fields),
                }
            )
            # Don't fail, just ignore unexpected fields
            data = {k: v for k, v in data.items() if k in allowed_fields}

        # Validate required fields
        required = ['name', 'email', 'service', 'message']
        for field in required:
            value = data.get(field, '').strip()
            if not value:
                return JsonResponse(
                    {'error': f'{field} is required'},
                    status=400
                )

        # Email format validation
        email = data['email'].strip()
        if not _validate_email(email):
            return JsonResponse(
                {'error': 'Invalid email address'},
                status=400
            )

        # Service validation (allowlist)
        valid_services = {'django', 'davinci', 'combined', 'not-sure'}
        service = data.get('service', '').strip()
        if service not in valid_services:
            return JsonResponse(
                {'error': 'Invalid service selection'},
                status=400
            )

        # Budget validation (allowlist)
        valid_budgets = {'under-1k', '1k-3k', '3k-5k', '5k-10k', '10k-plus', 'not-sure', 'retainer', ''}
        budget = data.get('budget', '').strip()
        if budget not in valid_budgets:
            budget = ''

        # Timeline validation (allowlist)
        valid_timelines = {'asap', '1-month', '2-3-months', '3-6-months', '6-months-plus', 'exploring', ''}
        timeline = data.get('timeline', '').strip()
        if timeline not in valid_timelines:
            timeline = ''

        # Sanitize all inputs
        name = _sanitize_header_value(data['name'].strip())
        email = _sanitize_header_value(email)
        service = _sanitize_header_value(service)
        budget = _sanitize_header_value(budget)
        timeline = _sanitize_header_value(timeline)
        message = _sanitize_email_body_value(data['message'].strip())

        # Build email content with sanitized values
        service_labels = {
            'django': 'Django + Bootstrap Development',
            'davinci': 'DaVinci Resolve Video Editing',
            'combined': 'Combined Package (Both)',
            'not-sure': 'Not Sure Yet',
        }

        budget_labels = {
            'under-1k': 'Under $1,000',
            '1k-3k': '$1,000 – $3,000',
            '3k-5k': '$3,000 – $5,000',
            '5k-10k': '$5,000 – $10,000',
            '10k-plus': '$10,000+',
            'not-sure': 'Not sure yet — guide me',
            'retainer': 'Monthly Retainer',
            '': 'Not specified',
        }

        timeline_labels = {
            'asap': 'ASAP',
            '1-month': 'Within 1 month',
            '2-3-months': '2–3 months',
            '3-6-months': '3–6 months',
            '6-months-plus': '6+ months',
            'exploring': 'Just exploring',
            '': 'Not specified',
        }

        subject = f"New Project Inquiry | {service_labels.get(service, 'General')} — RACHNAVA CREATION Website"
        message_body = f"""
New Project Inquiry — RACHNAVA CREATION Website
============================================================

This inquiry was submitted through the RACHNAVA CREATION website contact form.

CONTACT DETAILS
------------------------------------------------------------
Name     : {name}
Email    : {email}
Service  : {service_labels.get(service, service)}
Budget   : {budget_labels.get(budget, 'Not specified')}
Timeline : {timeline_labels.get(timeline, 'Not specified')}

PROJECT BRIEF
------------------------------------------------------------
{message}

------------------------------------------------------------
You can reply directly to {email} to respond to this inquiry.
------------------------------------------------------------
        """.strip()

        # Log the submission (without sensitive data)
        security_logger.info(
            'Contact form submitted',
            extra={
                'ip': client_ip,
                'service': service,
                'budget': budget,
                'timeline': timeline,
                'email_domain': email.split('@')[-1] if '@' in email else 'unknown',
            }
        )

        # Send email asynchronously (or synchronously if Celery not configured)
        try:
            if hasattr(settings, 'CELERY_BROKER_URL') and settings.CELERY_BROKER_URL:
                # Queue via Celery if configured
                from .tasks import send_contact_email
                send_contact_email.delay(subject, message_body, [getattr(settings, 'CONTACT_EMAIL', 'rachnavacreation@gmail.com')])
            else:
                # Synchronous fallback
                send_mail(
                    subject=subject,
                    message=message_body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[getattr(settings, 'CONTACT_EMAIL', 'rachnavacreation@gmail.com')],
                    fail_silently=False,
                )
        except Exception as e:
            logger.error(f"Failed to send contact email: {e}")
            security_logger.error(
                'Contact email send failed',
                extra={'ip': client_ip, 'error': str(e)}
            )
            # Don't fail the request - log and continue
            # In production, this should be queued via Celery

        return JsonResponse({'success': True})

    except json.JSONDecodeError:
        security_logger.warning(
            'Contact form invalid JSON',
            extra={'ip': client_ip}
        )
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.exception("Contact form error")
        security_logger.exception(
            'Contact form server error',
            extra={'ip': client_ip}
        )
        return JsonResponse({'error': 'Server error. Please try again later.'}, status=500)


def security_txt(request):
    """Serve security.txt for vulnerability disclosure (RFC 9116)."""
    content = """# RACHNAVA CREATION — Security Contact Information
# Per RFC 9116 (security.txt)

Contact: mailto:rachnavacreation@gmail.com
Contact: https://rachnavacreation.com/contact/
Preferred-Languages: en, hi
Encryption: https://rachnavacreation.com/.well-known/pgp-key.asc
Policy: https://rachnavacreation.com/security-policy/
Acknowledgments: https://rachnavacreation.com/hall-of-fame/
Hiring: https://rachnavacreation.com/careers/
Canonical: https://rachnavacreation.com/.well-known/security.txt
Expires: 2027-01-01T00:00:00.000Z
"""
    return HttpResponse(content, content_type='text/plain; charset=utf-8')


def robots_txt(request):
    """Serve robots.txt for search engine crawlers."""
    content = f"""# RACHNAVA CREATION — robots.txt

User-agent: *
Allow: /

# Disallow admin and sensitive paths
Disallow: /admin/
Disallow: /{settings.ADMIN_URL}
Disallow: /contact/submit/
Disallow: /api/

# Sitemap
Sitemap: https://rachnava.onrender.com/sitemap.xml
"""
    return HttpResponse(content, content_type='text/plain; charset=utf-8')


def sitemap_xml(request):
    """Publish the public pages so search engines can discover them."""
    urls = [
        'https://rachnava.onrender.com/',
        'https://rachnava.onrender.com/services/',
        'https://rachnava.onrender.com/portfolio/',
        'https://rachnava.onrender.com/about/',
        'https://rachnava.onrender.com/contact/',
    ]
    entries = ''.join(f'<url><loc>{url}</loc></url>' for url in urls)
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f'{entries}</urlset>'
    )
    return HttpResponse(content, content_type='application/xml; charset=utf-8')
