"""
RACHNAVA CREATION — URL Configuration
Add to your project's urls.py or create a new app.
"""

from django.urls import path
from . import views

app_name = 'rachnaVA'

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services, name='services'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('contact/submit/', views.contact_submit, name='contact_submit'),
    # Security and SEO
    path('.well-known/security.txt', views.security_txt, name='security_txt'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
]
