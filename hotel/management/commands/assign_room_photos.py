from django.core.management.base import BaseCommand
from hotel.models import Room
from django.core.files import File
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Assign photos to rooms based on their type'

    def handle(self, *args, **options):
        # Define photo mappings for each room type
        photo_mappings = {
            'single': 'single.jpeg',
            'double': 'double.jpg',
            'suite': 'suite.jpeg',
            'deluxe': 'deluxe.jpeg',
        }
        
        total_assigned = 0
        
        for room_type, photo_name in photo_mappings.items():
            photo_path = os.path.join(settings.MEDIA_ROOT, 'rooms', photo_name)
            
            if not os.path.exists(photo_path):
                self.stdout.write(self.style.WARNING(
                    f'Photo {photo_name} not found for {room_type} rooms. Skipping...'
                ))
                continue
            
            # Get all rooms of this type
            rooms = Room.objects.filter(room_type=room_type)
            
            if not rooms.exists():
                self.stdout.write(self.style.WARNING(
                    f'No {room_type} rooms found in the database. Skipping...'
                ))
                continue
            
            # Assign photo to each room
            count = 0
            for room in rooms:
                # Update even if room already has an image
                with open(photo_path, 'rb') as f:
                    room.image.save(photo_name, File(f), save=True)
                count += 1
            
            total_assigned += count
            self.stdout.write(self.style.SUCCESS(
                f'Assigned {photo_name} to {count} {room_type} room(s)'
            ))
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully assigned photos to {total_assigned} room(s) total'
        ))

