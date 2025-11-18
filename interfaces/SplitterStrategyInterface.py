from abc import ABC, abstractmethod
from typing import List, Tuple


class SplitterStrategyInterface(ABC):
    @abstractmethod
    def getClusters(coordinates: List[Tuple[float, float]]):
        pass
