from django.core.management.base import BaseCommand
from hotel.models import Room

class Command(BaseCommand):
    help = 'Update room capacities: single=1, double=2, deluxe=2, suite=2'

    def handle(self, *args, **options):
        # Define new capacity mappings
        capacity_mappings = {
            'single': 1,
            'double': 2,
            'deluxe': 2,
            'suite': 2,
        }
        
        total_updated = 0
        
        for room_type, new_capacity in capacity_mappings.items():
            rooms = Room.objects.filter(room_type=room_type)
            count = rooms.update(capacity=new_capacity)
            total_updated += count
            
            self.stdout.write(self.style.SUCCESS(
                f'Updated {count} {room_type} room(s) to capacity {new_capacity}'
            ))
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully updated {total_updated} room(s) total'
        ))

