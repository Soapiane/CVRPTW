from interfaces.ParcelsProviderInterface import ParcelsProvider
from models.destination import Destination
from models.parcel import Parcel

destinations = [
    Destination(name='ben talha', coordinates=(3.0806787958995465, 36.6488264073717), time_window=(0, 1440)),
    Destination(name='baraki', coordinates=(3.1015250455881027, 36.667698318494196), time_window=(120, 360)),
    Destination(name='Sidi Mousa', coordinates=(3.0908304653497605, 36.60432562485609), time_window=(180, 420)),
    #Destination(name='Bir Mourad Rais', coordinates=(50.242841940755208, 70.7322954453591), time_window=(240, 480)),
]  # List of destinations


class MockParcelsProvider(ParcelsProvider):
    def getParcels(self):
        return [
            Parcel(id=2, destination=destinations[0], weight=10, volume=20),
            Parcel(id=3, destination=destinations[1], weight=20, volume=10),
            Parcel(id=4, destination=destinations[1], weight=30, volume=10),
            Parcel(id=5, destination=destinations[2], weight=40, volume=10),
            #Parcel(id=6, destination=destinations[3], weight=50, volume=10),
        ]
