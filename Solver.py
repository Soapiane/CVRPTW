from models.destination import Destination
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


class Solver:

    waitingTime: int = 120 # allow waiting time (min)
    maxTime: int = 900 # maximum time (min) per vehicle in a route (15 hours)
    depotIndex: int = 0
    
    def __init__(self,CVRPTWSolver, MatricesProvider , GeographicManager , PCSplitter):
        self.CVRPTWSolver = CVRPTWSolver
        self.GeographicManager = GeographicManager
        self.MatricesProvider = MatricesProvider
        self.PCSplitter = PCSplitter



    
    def extractDestinationsCoordinates(self,destinations):

        return [destination.coordinates for destination in destinations]
    
    def extractWeightDemands(self,destinations,parcel_destination_index_map):
        # creating a list of weight demands of each destination
        demands_wieght = [0] * len(destinations)
        for i in range(len(destinations)):
            parcels_at_destination = parcel_destination_index_map[i]
            for parcel in parcels_at_destination:
                demands_wieght[i] += parcel.weight
        return demands_wieght
    
    def extractVolumeDemands(self,destinations,parcel_destination_index_map):
        demands_volume = [0] * len(destinations)
        for i in range(len(destinations)):
            parcels_at_destination = parcel_destination_index_map[i]
            for parcel in parcels_at_destination:
                demands_volume[i] += parcel.volume

        return demands_volume

    def prepareData(self, parcelsProvider , depot: Destination, vehicles_capacities: list):
        # getting the parcels
        parcels = parcelsProvider.getParcels()

        # creating list of destinations coordinates
        destinations = [parcel.destination for parcel in parcels]
        destinations.append(depot)
        destinations = list(set(destinations))
        destinations.remove(depot)
        destinations.insert(self.depotIndex, depot)

        destinations_coordiantes = self.extractDestinationsCoordinates(destinations)

        # creating a map between parcel and destination index
        parcel_destination_index_map = {}

        k = 0
        for destination in destinations:
            parcels_at_destination = [parcel for parcel in parcels if
                                      parcel.destination.coordinates == destination.coordinates]
            parcel_destination_index_map[k] = parcels_at_destination
            k += 1

        # creating a list of weight demands of each destination
        demands_wieght = self.extractWeightDemands(destinations,parcel_destination_index_map)

        # creating a list of volume demands of each destination
        demands_volume = self.extractVolumeDemands(destinations,parcel_destination_index_map)
        
        destinationCoordinatesClusterLabels = self.PCSplitter.getClusters(destinations_coordiantes)

        print("Cluster labels : ",destinationCoordinatesClusterLabels)


        # Count the number of unique clusters in the cluster labels
        nbClusters = len(set(destinationCoordinatesClusterLabels))



        data = {}        

        data['vehicle_capacitiesLB'] = [vehicle_capacities[0] for vehicle_capacities in vehicles_capacities]
        data['vehicle_capacitiesVL'] = [vehicle_capacities[1] for vehicle_capacities in vehicles_capacities]


        # Initialize an array of the same size of clusters 
        data['clustersData'] = [
            {
            'time_windows': [],
            'destinations': [],
            'parcels': [],  
            'demandLB': [],  
            'demandVL': []  
            } for _ in range(nbClusters)
        ]

        for i in range(len(destinations)):
            clusterIndex = destinationCoordinatesClusterLabels[i] - 1
            data['clustersData'][clusterIndex]['time_windows'].append(destinations[i].time_window)
            data['clustersData'][clusterIndex]['destinations'].append(destinations[i])
            data['clustersData'][clusterIndex]['parcels'].append(parcels[i])
            data['clustersData'][clusterIndex]['demandLB'].append(demands_wieght[i])
            data['clustersData'][clusterIndex]['demandVL'].append(demands_volume[i])




        return data, parcel_destination_index_map
    
    def solveCVRPTW(self, data , parcel_destination_index_map):
        try:
            # Create a list of nodes with deliveries and the depot
            nodes_with_deliveries = {self.depotIndex}
            for delivery in data['parcels']:
                nodes_with_deliveries.add(delivery.destination)

            # Create node index to variable index mapping
            manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                                   len(data['vehicle_capacitiesLB']),
                                                   self.depotIndex
                                                   )
            # Create Routing Model
            routing = pywrapcp.RoutingModel(manager)

            def time_callback(from_index, to_index):
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                return data['time_matrix'][from_node][to_node]

            transit_callback_index = routing.RegisterTransitCallback(time_callback)

            # Define cost of each arc.
            routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

            # Add Time Windows constraint
            time = 'Time'
            routing.AddDimension(
                transit_callback_index,
                self.waitingTime,  # allow waiting time (min)
                self.maxTime,  # maximum time (min) per vehicle in a route
                False,  # Don't force start cumul to zero.
                time)
            time_dimension = routing.GetDimensionOrDie(time)

            # Add time window constraints for each location except depot
            for location_idx, time_window in enumerate(data['time_windows']):
                if location_idx == self.depotIndex:
                    continue
                index = manager.NodeToIndex(location_idx)
                time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

            # Add time window constraints for each vehicle start node
            depot_idx = self.depotIndex
            for vehicle_id in range(len(data['vehicle_capacitiesLB'])):
                index = routing.Start(vehicle_id)
                time_dimension.CumulVar(index).SetRange(
                    data['time_windows'][depot_idx][0],
                    data['time_windows'][depot_idx][1])

            # Add time window constraints for each vehicle end node
            for i in range(len(data['vehicle_capacitiesLB'])):
                routing.AddVariableMinimizedByFinalizer(
                    time_dimension.CumulVar(routing.Start(i)))
                routing.AddVariableMinimizedByFinalizer(
                    time_dimension.CumulVar(routing.End(i)))

            # Add weight Capacity constraint
            def demand_callbackLB(from_index):
                from_node = manager.IndexToNode(from_index)
                return data['demandLB'][from_node]

            demandLB_callback_index = routing.RegisterUnaryTransitCallback(demand_callbackLB)

            routing.AddDimensionWithVehicleCapacity(
                demandLB_callback_index,
                0,  # null capacity slack
                data['vehicle_capacitiesLB'],  # vehicle maximum capacities
                True,  # start cumul to zero
                'CapacityWeight')

            # Add volume Capacity constraint
            def demand_callbackVL(from_index):
                from_node = manager.IndexToNode(from_index)
                return data['demandVL'][from_node]

            demandVL_callback_index = routing.RegisterUnaryTransitCallback(demand_callbackVL)

            routing.AddDimensionWithVehicleCapacity(
                demandVL_callback_index,
                0,  # null capacity slack
                data['vehicle_capacitiesVL'],  # vehicle maximum capacities
                True,  # start cumul to zero
                'CapacityVolume')



            search_parameters = pywrapcp.DefaultRoutingSearchParameters()
            search_parameters.first_solution_strategy = (
                routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
            
            search_parameters.time_limit.seconds = self.solvingTimeLimit

            solution = routing.SolveWithParameters(search_parameters)

            if solution:
                for vehicle_id in range(len(data['vehicle_capacitiesLB'])):
                    index = routing.Start(vehicle_id)
                    plan_output = f'Route for vehicle {vehicle_id}:\n'
                    parcels = []
                    while not routing.IsEnd(index):
                        deliveries_to_node = parcel_destination_index_map.get(manager.IndexToNode(index))

                        if deliveries_to_node:
                            for delivery in deliveries_to_node:
                                parcels.append(delivery)
                        plan_output += f' {data["destinations"][manager.IndexToNode(index)]} ->'
                        index = solution.Value(routing.NextVar(index))
                    plan_output += ' {}\n'.format(data["destinations"][manager.IndexToNode(index)])
                    plan_output += 'Time of the route: {}min\n'.format(
                        solution.Min(time_dimension.CumulVar(index)))
                    plan_output += f'Deliveries: {[str(parcel) for parcel in parcels]} \n'
                    plan_output += f'Total weight delivered: {sum([int(parcel.weight) for parcel in parcels])}/{data["vehicle_capacitiesLB"][vehicle_id]}\n'
                    plan_output += f'Total volume delivered: {sum([int(parcel.volume) for parcel in parcels])}/{data["vehicle_capacitiesVL"][vehicle_id]}\n'
                    print(plan_output)
            else:
                print('No solution found!')

        except Exception as e:
            print(f'An error occurred: {e}')
            pass

    
    def solve(self,depot,parcelsProvider,vehiclesCapacitiesArray):

        # Setp 1 : Get the data
        

        data , parcel_destination_index_map = self.prepareData(parcelsProvider,depot,vehiclesCapacitiesArray)

        print(data)
        print(parcel_destination_index_map)


        vechicleCapacitiesVL = data['vehicle_capacitiesVL']
        vechicleCapacitiesLB = data['vehicle_capacitiesLB']
        clusters = data['clustersData']

        # Step 2 : Solve the problem by affecting the optimal number of vehicles
        """
        for cluster in clusters:
            affectedVechicleCapacitiesVL = []
            affectedVechicleCapacitiesLB = []
            for vehicle in range(len(vechicleCapacitiesVL)):
                # Step 2 : Solve the problem
                if (len(vechicleCapacitiesVL) == 0):
                    print("No more vehicles to assign : Problem unsolvable")
                    break

                affectedVechicleCapacitiesLB.append(vechicleCapacitiesLB[vehicle])
                affectedVechicleCapacitiesVL.append(vechicleCapacitiesVL[vehicle])
                vechicleCapacitiesVL.pop(vehicle)
                vechicleCapacitiesLB.pop(vehicle)

                

                solution = self.CVRPTWSolver.solve(cluster,vechicleCapacitiesVL[vehicle],vechicleCapacitiesLB[vehicle])

                # Step 3 : Check if the solution is feasible
                if solution is not None:
                    print("Solution is feasible")
                    break
                else:
                    print("Solution is not feasible"

            """



        