from abc import ABC, abstractmethod
from typing import List, Tuple


class DateTimeMatricesProvider(ABC):
    @abstractmethod
    def getMatrices(coordinates: List[Tuple[float, float]]):
        pass
