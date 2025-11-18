from interfaces.SplitterStrategyInterface import SplitterStrategyInterface
import bisect

class StaticPCSplitter(SplitterStrategyInterface):

    # Define the static boundaries for latitude and longitude
    staticLngBoundaries = [3.077825345968731,3.2007750269249393]
    staticLatBoudaries = []

    @staticmethod
    def makeSequential(arr):
        seen = {}
        current_seq = 1
        seq = []
        
        for num in arr:
            if num not in seen:
                seen[num] = current_seq
                seq.append(current_seq)
                current_seq += 1
            else:
                seq.append(seen[num])
        return seq

    @staticmethod
    def initializeClustersArray(num_lat_boundaries,num_lng_boundaries):
        """
        Initializes a 2D array (matrix) to represent clusters based on the number of latitude and longitude boundaries.

        Input:
        - num_lat_boundaries: The number of latitude boundaries, which determines the number of rows in the matrix.
        - num_lng_boundaries: The number of longitude boundaries, which determines the number of columns in the matrix.

        Output:
        - A 2D list (matrix) of empty lists, with dimensions defined by num_lat_boundaries (rows) and num_lng_boundaries (columns).
        Each cell in this matrix is intended to hold coordinates that fall within the corresponding cluster.

        Example:
        If num_lat_boundaries is 3 and num_lng_boundaries is 2, this method will return a matrix of 3 rows and 2 columns,
        where each cell is an empty list: [[[], []], [[], []], [[], []]]. This matrix can then be used to organize coordinates into clusters.
        """
        return [[[] for _ in range(num_lng_boundaries)] for _ in range(num_lat_boundaries)]



    @classmethod
    def getClusters(cls, coordinates):
        """
        Distributes a set of coordinates into clusters based on predefined latitude and longitude boundaries.

        Input:
        - coordinates: A list of tuples, where each tuple represents the longitude and latitude of a point (lng, lat).

        Output:
        - A list of non-empty clusterLabels, where each clusterLabel is an integer that indicates the index of the cluster.
        """
        
        cls.staticLatBoudaries.sort()
        cls.staticLngBoundaries.sort()


        # Initialiser clusterLabels avec des zéros
        clusterLabels = [0] * len(coordinates)

        # Distribuer les coordonnées dans les clusters et remplir clusterLabels
        for i, coord in enumerate(coordinates):
            # Récupérer les coordonnées
            (lng, lat) = (coord[0], coord[1])

            # Trouver l'index du cluster en fonction des latitudes
            lat_cluster_index = bisect.bisect_right(cls.staticLatBoudaries, lat)

        
            # Trouver l'index du cluster en fonction des longitudes
            lng_cluster_index = bisect.bisect_right(cls.staticLngBoundaries, lng)

            # Calculer l'index du cluster (en commençant par 1)
            cluster_index = lat_cluster_index * (len(cls.staticLngBoundaries)+1) + lng_cluster_index + 1

            # Assigner l'index du cluster à la position correspondante dans clusterLabels
            clusterLabels[i] = cluster_index

        # Retourner clusterLabels
        clusterLabels = cls.makeSequential(clusterLabels)
        return clusterLabels
