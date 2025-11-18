from models.destination import Destination


class Parcel:
    def __init__(self, id, destination: Destination, weight: int = 0, volume: int = 0):
        self.id = id
        self.weight = weight
        self.destination = destination
        self.volume = volume

    def __str__(self):
        return f'Parcel {self.id} weighing {self.weight}kg going to {self.destination.name} with volume {self.volume}m3'
    
    def __repr__(self):
        return f'Parcel {self.id} weighing {self.weight}kg going to {self.destination.name} with volume {self.volume}m3'