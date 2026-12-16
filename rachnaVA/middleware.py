"""
Security Headers Middleware for RACHNAVA CREATION.

Adds comprehensive security headers including CSP, HSTS, and other protections.
"""

import re
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers to all responses.

    Headers added:
    - Content-Security-Policy (or Report-Only)
    - Strict-Transport-Security (HSTS)
    - X-Content-Type-Options
    - X-Frame-Options
    - Referrer-Policy
    - Permissions-Policy
    - Cross-Origin-Opener-Policy
    - Cross-Origin-Resource-Policy
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.csp_enabled = getattr(settings, 'CSP_DEFAULT_SRC', None) is not None
        self.csp_report_only = getattr(settings, 'CSP_REPORT_ONLY', True)
        super().__init__(get_response)

    def process_response(self, request, response):
        # Skip for static/media files
        if request.path.startswith(settings.STATIC_URL) or request.path.startswith('/media/'):
            return response

        self._add_security_headers(request, response)
        return response

    def _add_security_headers(self, request, response):
        """Add all security headers to the response."""

        # Content Security Policy
        if self.csp_enabled:
            csp_header = self._build_csp_header()
            header_name = 'Content-Security-Policy-Report-Only' if self.csp_report_only else 'Content-Security-Policy'
            response[header_name] = csp_header

        # HSTS (only in production with SSL)
        if not settings.DEBUG and getattr(settings, 'SECURE_HSTS_SECONDS', 0):
            hsts_value = f"max-age={settings.SECURE_HSTS_SECONDS}"
            if getattr(settings, 'SECURE_HSTS_INCLUDE_SUBDOMAINS', False):
                hsts_value += '; includeSubDomains'
            if getattr(settings, 'SECURE_HSTS_PRELOAD', False):
                hsts_value += '; preload'
            response['Strict-Transport-Security'] = hsts_value

        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'

        # Clickjacking protection
        response['X-Frame-Options'] = getattr(settings, 'X_FRAME_OPTIONS', 'DENY')

        # Referrer Policy
        response['Referrer-Policy'] = getattr(settings, 'SECURE_REFERRER_POLICY', 'strict-origin-when-cross-origin')

        # Permissions Policy (Feature Policy)
        permissions_policy = self._build_permissions_policy()
        if permissions_policy:
            response['Permissions-Policy'] = permissions_policy

        # Cross-Origin policies
        response['Cross-Origin-Opener-Policy'] = 'same-origin'
        response['Cross-Origin-Resource-Policy'] = 'same-origin'

        # Remove server header information
        if 'Server' in response:
            del response['Server']

        # X-Permitted-Cross-Domain-Policies (for Adobe Flash/PDF - legacy but harmless)
        response['X-Permitted-Cross-Domain-Policies'] = 'none'

    def _build_csp_header(self):
        """Build Content-Security-Policy header value from settings."""
        directives = []

        csp_map = {
            'default-src': getattr(settings, 'CSP_DEFAULT_SRC', []),
            'style-src': getattr(settings, 'CSP_STYLE_SRC', []),
            'script-src': getattr(settings, 'CSP_SCRIPT_SRC', []),
            'font-src': getattr(settings, 'CSP_FONT_SRC', []),
            'img-src': getattr(settings, 'CSP_IMG_SRC', []),
            'connect-src': getattr(settings, 'CSP_CONNECT_SRC', []),
            'frame-ancestors': getattr(settings, 'CSP_FRAME_ANCESTORS', []),
            'form-action': getattr(settings, 'CSP_FORM_ACTION', []),
            'base-uri': getattr(settings, 'CSP_BASE_URI', []),
            'object-src': getattr(settings, 'CSP_OBJECT_SRC', []),
        }

        for directive, sources in csp_map.items():
            if sources:
                directives.append(f"{directive} {' '.join(sources)}")

        # Add report-uri if configured
        report_uri = getattr(settings, 'CSP_REPORT_URI', None)
        if report_uri:
            directives.append(f"report-uri {report_uri}")

        return '; '.join(directives)

    def _build_permissions_policy(self):
        """Build Permissions-Policy header value."""
        policies = [
            'geolocation=()',
            'microphone=()',
            'camera=()',
            'magnetometer=()',
            'gyroscope=()',
            'accelerometer=()',
            'payment=()',
            'usb=()',
            'bluetooth=()',
            'midi=()',
            'sync-xhr=()',
            'autoplay=()',
            'encrypted-media=()',
            'picture-in-picture=()',
            'fullscreen=(self)',
        ]
        return ', '.join(policies)


class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple in-memory rate limiting middleware.
    For production, use django-ratelimit or Redis-based solution.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.enabled = getattr(settings, 'RATELIMIT_ENABLE', True)
        self.contact_per_hour = getattr(settings, 'RATELIMIT_CONTACT_PER_HOUR', 10)
        self.contact_per_day = getattr(settings, 'RATELIMIT_CONTACT_PER_DAY', 50)
        self._cache = {}  # In production, use Redis/memcached
        super().__init__(get_response)

    def process_request(self, request):
        if not self.enabled:
            return None

        # Only rate limit contact form submissions
        if request.path == '/contact/submit/' and request.method == 'POST':
            client_ip = self._get_client_ip(request)
            if self._is_rate_limited(client_ip):
                from django.http import JsonResponse
                return JsonResponse(
                    {'error': 'Too many requests. Please try again later.'},
                    status=429
                )
        return None

    def _get_client_ip(self, request):
        """Extract client IP, considering proxies."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', 'unknown')

    def _is_rate_limited(self, ip):
        """Check if IP has exceeded rate limits."""
        import time
        now = time.time()
        hour_ago = now - 3600
        day_ago = now - 86400

        if ip not in self._cache:
            self._cache[ip] = []

        # Clean old entries
        self._cache[ip] = [ts for ts in self._cache[ip] if ts > day_ago]

        # Count requests in last hour and day
        hour_count = sum(1 for ts in self._cache[ip] if ts > hour_ago)
        day_count = len(self._cache[ip])

        if hour_count >= self.contact_per_hour or day_count >= self.contact_per_day:
            return True

        # Record this request
        self._cache[ip].append(now)
        return False