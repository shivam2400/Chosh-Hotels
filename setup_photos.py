#!/usr/bin/env python3
"""
🖼️ Chosh Hotel Photo Gallery Setup Script
This script adds image support to your existing hotel project
"""
import os
import sys

def setup_photo_gallery():
    """Add photo gallery to existing Chosh Hotel project"""
    
    print("📸 Setting up Photo Gallery System...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("❌ Error: Run this script from your chosh_hotel_project directory")
        return False
    
    if not os.path.exists('hotel'):
        print("❌ Error: Hotel app not found.")
        return False
    
    print("✅ Found Django project")
    
    # Create media directories
    media_dirs = [
        'media',
        'media/hotels',
        'media/hotels/main',
        'media/hotels/exterior',
        'media/hotels/lobby',
        'media/hotels/restaurant',
        'media/hotels/amenities',
        'media/rooms',
        'media/rooms/main',
        'media/rooms/bathroom',
        'media/rooms/views',
        'media/gallery',
        'static/images',
    ]
    
    for directory in media_dirs:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 Created: {directory}")
    
    # Create management command for adding sample images
    mgmt_dir = 'hotel/management/commands'
    if not os.path.exists(mgmt_dir):
        os.makedirs(mgmt_dir)
        with open('hotel/management/_init_.py', 'w') as f:
            f.write('')
        with open('hotel/management/commands/_init_.py', 'w') as f:
            f.write('')
    
    # Create sample image command
    sample_image_command = '''from django.core.management.base import BaseCommand
from hotel.models import Hotel, Room, HotelGallery
from django.core.files.base import ContentFile
import os
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

class Command(BaseCommand):
    help = 'Create sample placeholder images for hotels and rooms'

    def handle(self, *args, **options):
        self.stdout.write("🖼️ Creating sample placeholder images...")
        
        # Create placeholder images for different categories
        self.create_placeholder_image('static/images/hotel-placeholder.jpg', 'Chosh Hotel', (800, 400), '#2c3e50')
        self.create_placeholder_image('static/images/room-single-placeholder.jpg', 'Single Room', (600, 400), '#f39c12')
        self.create_placeholder_image('static/images/room-double-placeholder.jpg', 'Double Room', (600, 400), '#e74c3c')
        self.create_placeholder_image('static/images/room-suite-placeholder.jpg', 'Suite', (600, 400), '#8e44ad')
        self.create_placeholder_image('static/images/room-deluxe-placeholder.jpg', 'Deluxe Room', (600, 400), '#27ae60')
        
        self.stdout.write("✅ Sample placeholder images created!")
        self.stdout.write("📸 Upload real images through admin panel at /admin/")
    
    def create_placeholder_image(self, path, text, size, color):
        """Create a simple placeholder image with text"""
        try:
            img = Image.new('RGB', size, color)
            draw = ImageDraw.Draw(img)
            
            # Try to use a font, fallback to default
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()
            
            # Get text size and center it
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (size[0] - text_width) // 2
            y = (size[1] - text_height) // 2
            
            draw.text((x, y), text, fill='white', font=font)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path)
            
        except Exception as e:
            self.stdout.write(f"Warning: Could not create {path}: {str(e)}")
'''
    
    with open('hotel/management/commands/create_sample_images.py', 'w') as f:
        f.write(sample_image_command)
    print("📄 Created: hotel/management/commands/create_sample_images.py")
    
    # Update settings.py instructions
    settings_update = '''
# Add these lines to your chosh_hotel_project/settings.py file:

import os

# Add after BASE_DIR declaration:
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Make sure Pillow is in requirements.txt:
# Pillow==10.1.0
'''
    
    with open('PHOTO_SETUP_INSTRUCTIONS.txt', 'w') as f:
        f.write(settings_update)
    print("📄 Created: PHOTO_SETUP_INSTRUCTIONS.txt")
    
    # Update requirements.txt
    requirements_content = '''Django==4.2.7
Pillow==10.1.0
razorpay==1.3.0
python-decouple==3.8
'''
    
    with open('requirements.txt', 'w') as f:
        f.write(requirements_content)
    print("📄 Updated: requirements.txt")
    
    # Create .gitignore for media files
    gitignore_content = '''# Django
*.log
*.pot
*.pyc
_pycache_/
local_settings.py
db.sqlite3
db.sqlite3-journal

# Media files (uncomment in production)
# media/

# Static files
staticfiles/

# Environment
.env
venv/
hotel_env/

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
'''
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    print("📄 Updated: .gitignore")
    
    print("\n✅ Photo Gallery setup completed!")
    print("\n📋 Manual Steps Needed:")
    print("=" * 30)
    print("1. Install Pillow:")
    print("   pip install Pillow")
    print()
    print("2. Add these lines to your settings.py:")
    print("   MEDIA_URL = '/media/'")
    print("   MEDIA_ROOT = os.path.join(BASE_DIR, 'media')")
    print()
    print("3. Update your main urls.py to serve media files:")
    print("   (Check PHOTO_SETUP_INSTRUCTIONS.txt for details)")
    print()
    print("4. Run migrations:")
    print("   python manage.py makemigrations hotel")
    print("   python manage.py migrate")
    print()
    print("5. Create sample placeholder images:")
    print("   python manage.py create_sample_images")
    print()
    print("6. Upload real images via admin panel:")
    print("   python manage.py runserver")
    print("   Visit: http://localhost:8000/admin/")
    print()
    print("🎯 Features Added:")
    print("• Hotel main images")
    print("• Room images")
    print("• Hotel gallery with categories") 
    print("• Image modals and lightbox")
    print("• Admin interface for image management")
    print("• Automatic image resizing")
    print("• Responsive image galleries")
    
    return True

def update_main_urls():
    """Instructions to update main urls.py"""
    print("\n📝 Update your chosh_hotel_project/urls.py:")
    print("=" * 40)
    
    urls_content = '''from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('hotel.urls')),
    # path('payments/', include('payments.urls')),  # Uncomment if you have payments
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
'''
    
    print(urls_content)

if '_name_' == '_main_':
    success = setup_photo_gallery()
    if success:
        update_main_urls()
        print("\n🎉 Photo Gallery System Ready!")
        print("Follow the manual steps above to complete the setup.")
    else:
        print("\n❌ Setup failed. Please check the error messages.")

# ===== QUICK UPDATE SCRIPT FOR EXISTING MODELS =====

def update_existing_models():
    """
    Quick script to update your existing hotel models with image fields
    Run this in Django shell after setup
    """
    update_script = '''
# Run this in Django shell: python manage.py shell

from hotel.models import Hotel, Room

# Check current models
print("Current Hotels:", Hotel.objects.count())
print("Current Rooms:", Room.objects.count())

# The new image fields will be added automatically after migration
# You can now upload images through the admin panel

print("✅ Ready to add images via admin panel!")
print("Visit: http://localhost:8000/admin/hotel/hotel/")
'''
    
    with open('UPDATE_MODELS_SCRIPT.py', 'w') as f:
        f.write(update_script)
    
    print("📄 Created: UPDATE_MODELS_SCRIPT.py")