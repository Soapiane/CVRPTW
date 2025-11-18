from interfaces import DateTimeMatricesProvider

class DefaultMatricesProvider:
    def __init__(self,
                 dateTimeMatricesProvider:DateTimeMatricesProvider
                 ):
        self.matrixProvider = dateTimeMatricesProvider

    @staticmethod
    def splitArray(big_array, M):
        """
        Splits a large array into smaller sub-arrays, each with a maximum of M elements.

        Input:
        - big_array: The large array to be split.
        - M: The maximum number of elements each sub-array should have.

        Output:
        - A list of tuples, where each tuple contains a sub-array of up to M elements and a list of indices representing the positions of these elements in the original array.

        Example:
        Given a big_array with 10 elements and M set to 3, this method will return a list of 4 tuples. The first three tuples will each contain a sub-array of 3 elements and their indices, and the last tuple will contain a sub-array with the remaining 1 element and its index.
        """
        # Split big_array into sub-arrays of max M elements
        return  [
                 (
                    big_array[i:i+M], 
                    list(range(i, min(i+M, len(big_array))))
                 ) 
                 for i in range(0, len(big_array), M)
                ]
        
    def fillMatrices(self, timeMatrix, subTimeMatrix, distanceMatrix , subDistanceMatrix , sourceIndices, destinationIndices):
        """
        Updates the main time and distance matrices with values from sub-matrices.

        Input:
        - timeMatrix: The main matrix for time values.
        - subTimeMatrix: A sub-matrix containing time values to update the main matrix.
        - distanceMatrix: The main matrix for distance values.
        - subDistanceMatrix: A sub-matrix containing distance values to update the main matrix.
        - sourceIndices: Indices of the source coordinates in the main matrices.
        - destinationIndices: Indices of the destination coordinates in the main matrices.

        Output:
        - The main timeMatrix and distanceMatrix are updated in place with values from the sub-matrices.

        Example:
        Given main matrices for time and distance, and corresponding sub-matrices with updated values for specific source and destination indices, this method updates the main matrices with those values, ensuring that the overall matrices contain the most accurate and up-to-date information.
        """
        for i, sourceIndex in enumerate(sourceIndices):
                    for j, destinationIndex in enumerate(destinationIndices):
                        timeMatrix[sourceIndex][destinationIndex] = subTimeMatrix[i][j]
                        distanceMatrix[sourceIndex][destinationIndex] = subDistanceMatrix[i][j]

    def getMatrices(self, coordinates):
        """
        Generates time and distance matrices for a set of coordinates by splitting the coordinates into manageable sub-arrays and updating the matrices incrementally.

        Input:
        - coordinates: A list of coordinates for which to calculate time and distance matrices.

        Output:
        - A tuple containing the complete time and distance matrices for the given set of coordinates.

        Example:
        Given a list of coordinates, this method calculates the complete time and distance matrices by breaking down the problem into smaller, more manageable parts and incrementally building up the final matrices.
        """

        # Initialize the distance and time matrices
        distanceMatrix = [[0 for _ in range(len(coordinates))] for _ in range(len(coordinates))]
        timeMatrix = [[0 for _ in range(len(coordinates))] for _ in range(len(coordinates))]

        # Split the coordinates into sub-arrays of max MAX_COORDINATES elements
        splittedCoordinates = self.splitArray(coordinates, self.matrixProvider.MAX_COORDINATES)
        
        # Get the time and distance matrices between the source and destination coordinates
        for sourceCoordinates, sourceIndices in splittedCoordinates:
            for destinationCoordinates, destinationIndices in splittedCoordinates:
                # Get the time and distance matrices between the source and destination coordinates
                subTimeMatrix, subDistanceMatrix = self.matrixProvider.getMatrices(sourceCoordinates, destinationCoordinates)
                # Update the time and distance matrices with the sub-matrices
                # self.fill
                self.fillMatrices(
                     timeMatrix= timeMatrix, 
                     subTimeMatrix= subTimeMatrix, 
                     distanceMatrix= distanceMatrix, 
                     subDistanceMatrix= subDistanceMatrix, 
                     sourceIndices= sourceIndices, destinationIndices= destinationIndices
                )

        return timeMatrix, distanceMatrix
            