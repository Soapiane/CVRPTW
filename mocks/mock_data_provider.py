from interfaces.DateTimeMatricesProvider import DateTimeMatricesProvider

# Example data (replace with actual data import)
time_windows = [(0, 1440), (60, 300), (120, 360), (180, 420)]  # Time windows for each location
vehicle_capacitiesLB = [50, 50]  # Capacities of each vehicle
distanceMatrix = [[0, 10, 20, 30], [10, 0, 15, 25], [20, 15, 0, 10], [30, 25, 10, 0]]  # Distance matrix
TimeMatrix = [[0, 10, 20, 30], [10, 0, 15, 25], [20, 15, 0, 10], [30, 25, 10, 0]]  # Time matrix
destinations = ['ben talha', 'baraki', 'nyc', 'london']  # List of destinations
deliveries = [
    {'destination': 1, 'demand': 10},
    {'destination': 2, 'demand': 20},
    {'destination': 2, 'demand': 30},
    {'destination': 3, 'demand': 40},
]


class MockDataProvider(DateTimeMatricesProvider):

    def getData(self):
        demandLB = [0]*len(distanceMatrix)
        for delivery in deliveries:
            demandLB[delivery['destination']] += delivery['demand']
        data = {'time_matrix': TimeMatrix,
                'time_windows': time_windows,
                'distance_matrix': distanceMatrix,
                'demandLB': demandLB,
                'vehicle_capacitiesLB': vehicle_capacitiesLB,
                'depot': 0,
                'deliveries': deliveries,
                'destinations': destinations,
                }
        return data
