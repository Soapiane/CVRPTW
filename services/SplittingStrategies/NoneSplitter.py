from interfaces.SplitterStrategyInterface import SplitterStrategyInterface

# This class works as a default class that does not cluster the coordinates in any way
class NoneSplitter(SplitterStrategyInterface):
    
    @staticmethod
    def getClusters(coordinates):
        """
        Returns the input list of coordinates as a single cluster.

        Input:
        - coordinates: A list of tuples, where each tuple represents a coordinate (e.g., (latitude, longitude)).

        Output:
        - A list containing 1 values, which is the original list of coordinates.

        Example:
        Given a list of coordinates, this method treats the entire list as a single cluster and returns it. This approach might be used in contexts where no clustering is required, or as a placeholder for more complex clustering logic to be implemented later.
        """

        # Returns an array of coordinates with the same length as coordinates and full of 1
        return [1 for _ in range(len(coordinates))]