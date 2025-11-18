from abc import ABC, abstractmethod
from typing import List, Tuple

class GeographicServiceInterface(ABC):
    @abstractmethod
    def getMatrices(SourceCoordinates: List[Tuple[float, float]], DestinationCoordinates: List[Tuple[float, float]]):
        pass
