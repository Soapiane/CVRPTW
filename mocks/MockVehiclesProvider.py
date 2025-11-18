from interfaces.VehiclesProviderInterface import VehicleProvider




class MockVehiclesProvider(VehicleProvider):
    @staticmethod
    def getVehicles():
        # List of vehicle capacities
        return [50 , 50]