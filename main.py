from CVRPTWSolver import CVRPTWSolver
from mocks.MockParcelsProvider import MockParcelsProvider
from services.GeographicManagers.MapBoxGeographicManager import MapBoxGeographicManager
from services.GeographicManagers.GoogleMapsGeographicManager import GoogleMapsGeographicManager
from services.MatricesProviders.DefaultMatricesProvider import DefaultMatricesProvider
from models.destination import Destination
from mocks.MockVehiclesProvider import MockVehiclesProvider
from services.SplittingStrategies.StaticPCSplitter import StaticPCSplitter
from services.SplittingStrategies.DynamicPCSplitter import DynamicPCSplitter
from services.SplittingStrategies.NoneSplitter import NoneSplitter

from Solver import Solver
import numpy as np
import time

# IMPORTANT : ALL THE COORDINATES IN THE APP ARE IN FORMAT (Longitude, Latitude) WHICH IS THE OPPOSITE OF THE USUAL FORMAT (Latitude, Longitude)

def main():

    geographicManager = GoogleMapsGeographicManager()

    # Create the data provider
    matrices_provider = DefaultMatricesProvider(geographicManager)

    # create the parcels provider
    parcels_provider = MockParcelsProvider()

    # Get vehicles capacities
    vehicles_capacities = MockVehiclesProvider.getVehicles()

    # creating the problem solver and injecting the data provider
    solver = CVRPTWSolver(matrices_provider, parcels_provider)

    # Solve the problem
    solver.solve(
        vehicles_capacities=[(50, 20), (50, 30)],  # List of vehicles capacities (weight, volume)
        depot=Destination(
            name='Depot(Khraisia)',
            coordinates=(2.9836329303471465, 36.667681146377475),
            time_window=(0, 1440)
        )
    )


main()
