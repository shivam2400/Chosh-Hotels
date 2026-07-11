from django.core.management.base import BaseCommand
from hotel.models import Room
from django.core.files import File
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Assign photo to all suite rooms'

    def add_arguments(self, parser):
        parser.add_argument(
            '--photo',
            type=str,
            help='Path to the photo file (relative to media/rooms or absolute path)',
            default=None,
        )

    def handle(self, *args, **options):
        photo_path = options.get('photo')
        
        # If no photo specified, look for common suite room image names
        if not photo_path:
            # Try to find a suite room image in media/rooms
            possible_names = [
                'suite_room.jpg',
                'suite-room.jpg',
                'room_suite.jpg',
                'suite.jpg'
            ]
            
            for name in possible_names:
                test_path = os.path.join(settings.MEDIA_ROOT, 'rooms', name)
                if os.path.exists(test_path):
                    photo_path = test_path
                    break
            
            if not photo_path:
                self.stdout.write(self.style.ERROR(
                    'No photo specified and no default suite room image found.\n'
                    'Please provide a photo path using --photo option or place an image named '
                    'suite_room.jpg in media/rooms/'
                ))
                return
        else:
            # If relative path, assume it's in media/rooms
            if not os.path.isabs(photo_path):
                photo_path = os.path.join(settings.MEDIA_ROOT, 'rooms', photo_path)
        
        if not os.path.exists(photo_path):
            self.stdout.write(self.style.ERROR(f'Photo not found at {photo_path}'))
            return
        
        # Get all suite rooms
        suite_rooms = Room.objects.filter(room_type='suite')
        
        if not suite_rooms.exists():
            self.stdout.write(self.style.WARNING('No suite rooms found in the database'))
            return
        
        # Get the filename from the path
        filename = os.path.basename(photo_path)
        
        # Assign photo to each suite room
        count = 0
        for room in suite_rooms:
            if not room.image:  # Only assign if room doesn't already have an image
                with open(photo_path, 'rb') as f:
                    room.image.save(filename, File(f), save=True)
                count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'Successfully assigned photo to {count} suite room(s)'
        ))

