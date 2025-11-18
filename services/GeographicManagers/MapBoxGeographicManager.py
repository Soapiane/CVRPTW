from interfaces.GeographicServiceInterface import GeographicServiceInterface
import requests
import os
from dotenv import load_dotenv
from typing import List, Tuple

load_dotenv()


class MapBoxGeographicManager(GeographicServiceInterface):
    # Declaring constant variables
    TOKEN = os.getenv("MAPBOX_TOKEN")
    DEFAULT_PROFILE = "driving"
    BASE_URL = "https://api.mapbox.com/directions-matrix/v1/mapbox"
    MAX_COORDINATES = 10 # Maximum number of coordinates that can be sent to the API
    MIN_COORDINATES = 2 # Minimum number of coordinates that can be sent to the API

    @classmethod
    def validate_coordinates(cls,coordinates):
        """
        Validates the list of coordinates to ensure it meets the API requirements.

        Parameters:
        - coordinates (list of tuples): A list of coordinate tuples, where each tuple contains latitude and longitude as floats.

        Raises:
        - ValueError: If the number of coordinates is less than 2 or more than 25.
        """
        if len(coordinates) > cls.MAX_COORDINATES:
            raise ValueError("Too many coordinates")

    @staticmethod
    def format_coordinates(coordinates):
        """
        Formats a list of coordinates into a string suitable for the API request.

        Parameters:
        - coordinates (list of tuples): A list of coordinate tuples, where each tuple contains latitude and longitude as floats.

        Returns:
        - str: A semicolon-separated string of coordinates, formatted as "longitude,latitude".
        """
        return ";".join([f"{coord[0]},{coord[1]}" for coord in coordinates])

    @staticmethod
    def make_api_request(url):
        """
        Makes an API request to the given URL and returns the JSON response.

        Parameters:
        - url (str): The URL to send the request to.

        Returns:
        - dict: The JSON response from the API.

        Raises:
        - Exception: If the API request fails with a status code other than 200.

        """
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            print(response.json())
            raise Exception(f"API request failed with status code {response.status_code}")
        
    @staticmethod
    def formatIndexes(indices):
        return ";".join(indices)

    @classmethod
    def getMatrices(cls,SourceCoordinates: List[Tuple[float, float]], DestinationCoordinates: List[Tuple[float, float]], profile=DEFAULT_PROFILE):
        """

        Get the time and distance matrix between a list of coordinates

        Parameters:
        - coordinates (list of tuples): A list of coordinate tuples, where each tuple contains latitude and longitude as floats.
        - profile (str): The profile to use for the request. Defaults to "driving".

        Returns:
        - dict: A dictionary containing the time and distance matrices as lists of lists.

        Raises:
        - ValueError: If the number of coordinates is less than 2 or more than 25.
        - Exception: If the API request fails or the response is missing required data.
        """

        # Validate the coordinates
        cls.validate_coordinates(SourceCoordinates)
        cls.validate_coordinates(DestinationCoordinates)

        # Turn the coordinates to a string
        formatted_coordinates = cls.format_coordinates(SourceCoordinates + DestinationCoordinates)

        # Format sources and destinations
        source_indices = [str(i) for i, _ in enumerate(SourceCoordinates)]
        destination_indices = [
            str(
                len(SourceCoordinates) + i
                ) 
                for i, 
            _ in enumerate(DestinationCoordinates)]
        
        formatted_sources = cls.formatIndexes(source_indices)
        formatted_destinations = cls.formatIndexes(destination_indices)

        # Make the API request
        # Generate the link
        url = f"{cls.BASE_URL}/{profile}/{formatted_coordinates}?sources={formatted_sources}&destinations={formatted_destinations}&annotations=distance,duration&access_token={cls.TOKEN}"
        # Send request
        dataResponse = cls.make_api_request(url)

        # Check if the response contains the required data
        if ('durations' not in dataResponse) or ('distances' not in dataResponse):
            raise Exception("Failed to retrieve data from the API : a parameter is missing in the response")

        # Cast the units to the right format : Time in minutes 
        time_matrix = list(
            list(
                map(
                    lambda x: x / 60, time_vector
                    )
                ) for time_vector in dataResponse['durations']
            )
        
        # Cast the units to the right format : Distance in kilometers
        distance_matrix = list(
            list(
                map(
                    lambda x: x / 1000, distance_vector
                    )
                ) for distance_vector in dataResponse['distances']
            )

        #return data
        return time_matrix, distance_matrix
