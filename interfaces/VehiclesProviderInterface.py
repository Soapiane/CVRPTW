from abc import ABC, abstractmethod


class VehicleProvider(ABC):
    @abstractmethod
    def getVehicles(self):
        pass
