from abc import ABC, abstractmethod


class DataProvider(ABC):
    @abstractmethod
    def getData(coordinates: list):
        pass


