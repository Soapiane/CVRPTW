from abc import ABC, abstractmethod


class ParcelsProvider(ABC):
    @abstractmethod
    def getParcels(self):
        pass
