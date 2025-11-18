class Destination:
    def __init__(self, name: str, coordinates: tuple, time_window: tuple):
        self.name = name
        self.coordinates = coordinates
        self.time_window = time_window

    def __hash__(self):
        return hash(self.coordinates)

    def __str__(self):
        return f'{self.name} with time window {self.time_window}'

    def __repr__(self):
        return f'{self.name} with time window {self.time_window}'


