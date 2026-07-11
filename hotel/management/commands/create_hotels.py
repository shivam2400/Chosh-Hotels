
from django.core.management.base import BaseCommand
from hotel.models import Hotel, Room

class Command(BaseCommand):
    help = 'Create sample hotels and rooms'

    def handle(self, *args, **options):
        hotels_data = [
            {
                'city': 'mumbai', 'address': 'Marine Drive, Mumbai', 
                'phone': '+91-22-12345678', 'email': 'mumbai@choshhotel.com',
                'description': 'Luxury hotel overlooking the Arabian Sea.',
                'total_rooms': 40, 'amenities': 'WiFi, Pool, Spa, Restaurant, Bar, Gym'
            },
            {
                'city': 'delhi', 'address': 'Connaught Place, New Delhi',
                'phone': '+91-11-12345678', 'email': 'delhi@choshhotel.com', 
                'description': 'Premium hotel in the heart of New Delhi.',
                'total_rooms': 40, 'amenities': 'WiFi, Restaurant, Bar, Gym, Conference Hall'
            },
            {
                'city': 'bangalore', 'address': 'MG Road, Bangalore',
                'phone': '+91-80-12345678', 'email': 'bangalore@choshhotel.com',
                'description': 'Modern hotel in Silicon Valley of India.',
                'total_rooms': 40, 'amenities': 'WiFi, Business Center, Restaurant, Pool'
            },
            {
                'city': 'chennai', 'address': 'Marina Beach Road, Chennai',
                'phone': '+91-44-12345678', 'email': 'chennai@choshhotel.com',
                'description': 'Beachfront hotel with South Indian hospitality.',
                'total_rooms': 40, 'amenities': 'WiFi, Restaurant, Beach Access, Spa'
            },
            {
                'city': 'kolkata', 'address': 'Park Street, Kolkata', 
                'phone': '+91-33-12345678', 'email': 'kolkata@choshhotel.com',
                'description': 'Heritage hotel in the City of Joy.',
                'total_rooms': 40, 'amenities': 'WiFi, Restaurant, Cultural Shows, Library'
            },
            {
                'city': 'ahmedabad', 'address': 'Sindhu bhawan, Ahmedabad',
                'phone': '+91-01-12345678', 'email': 'amdavad@choshhotel.com',
                'description': 'Modern hotel in the Heritage city of India',
                'total_rooms': 40, 'amenities': 'WiFi, Business Center, Restaurant, Pool, Spa, Lounge, Gym, Library'
            }
        ]
        
        for hotel_data in hotels_data:
            hotel, created = Hotel.objects.get_or_create(
                name='Chosh Hotel', city=hotel_data['city'], defaults=hotel_data
            )
            
            if created:
                room_types = [('single', 2500), ('double', 4000), ('suite', 8000), ('deluxe', 6000)]
                # Define capacity for each room type
                capacity_mappings = {
                    'single': 1,
                    'double': 2,
                    'deluxe': 2,
                    'suite': 2,
                }
                for room_type, price in room_types:
                    for i in range(1, 11):
                        Room.objects.create(
                            hotel=hotel, room_number=f"{room_type[0].upper()}{i:02d}",
                            room_type=room_type, price_per_night=price,
                            capacity=capacity_mappings.get(room_type, 2)
                        )
                
                self.stdout.write(self.style.SUCCESS(f'Created {hotel.name} in {hotel.get_city_display()}'))
