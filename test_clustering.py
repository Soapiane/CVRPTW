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

cvrptwSolver = []

mockParcelsProvider = MockParcelsProvider()

geographicManager = GoogleMapsGeographicManager()

matricesProvider = DefaultMatricesProvider(geographicManager)

mockVehiclesProvider = MockVehiclesProvider()

pCSplitter = NoneSplitter()

solver = Solver(cvrptwSolver, matricesProvider , geographicManager , pCSplitter )

solver.solve(
    depot = Destination(
        name = 'Depot(Khraisia)',
        coordinates = (2.9836329303471465, 36.667681146377475),
        time_window = (0, 1440)
    ),
    parcelsProvider = mockParcelsProvider,
    vehiclesCapacitiesArray = [(50, 20), (50, 30)]
)

