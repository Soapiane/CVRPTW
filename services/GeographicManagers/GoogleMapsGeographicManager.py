from interfaces.GeographicServiceInterface import GeographicServiceInterface
import requests
from typing import List, Tuple
import os
from dotenv import load_dotenv

load_dotenv()


class GoogleMapsGeographicManager(GeographicServiceInterface):

    # Declaring constant variables
    TOKEN = os.getenv("GOOGLE_MAPS_TOKEN")
    BASE_URL = "https://maps.googleapis.com/maps/api/distancematrix/json?"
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
        if len(coordinates) < 1:
            raise ValueError("Not enough coordinates")
        elif len(coordinates) > cls.MAX_COORDINATES:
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
        # Join each latitude and longitude pair with '%2C', and each pair with '%7C'
        return '%7C'.join(f"{lat}%2C{lng}" for lng, lat in coordinates)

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
            raise Exception(f"API request failed with status code {response.status_code}")

    @staticmethod
    def parseResponse(ApiResponse):
        """
        This method parses the response from a Google Maps API request to extract distance and duration information.

        Input:
        - dataResponse: A dictionary representing the JSON response from the Google Maps API. It is expected to have a key "rows",
        where each item in "rows" represents a set of elements. Each element should contain "distance" and "duration" information,
        with both "value" (numeric) and "text" (string) representations. The structure is as follows:
        {
            "rows": [
            {
                "elements": [
                {
                    "distance": {"text": "16.7 km", "value": 16654},
                    "duration": {"text": "27 mins", "value": 1642},
                    "status": "OK"
                },
                ...
                ]
            },
            ...
            ]
        }

        Output:
        - A tuple containing two lists:
        - The first list contains squared arrays of durations (in minutes), where each inner list corresponds to the durations
            from one item in "rows".
        - The second list contains squared arrays of distances (in kilometers), where each inner list corresponds to the distances
            from one item in "rows".

        Exceptions:
        - Raises an Exception with the message "Failed to retrieve data from the API : Unexpected response format got from google"
        if either "distance" or "duration" information is missing in any of the elements. This is to ensure that the method
        only processes well-structured and complete data responses from the API.

        Example:
        Given a dataResponse input, the method will process it to extract and convert distance and duration information into
        more usable formats (kilometers and minutes), organizing them into squared arrays for easy access and manipulation.
        """

        if (ApiResponse['status'] == "MAX_ELEMENTS_EXCEEDED"):
            raise Exception("Failed to retrieve data from the API : MAX_ELEMENTS_EXCEEDED")
        
        ApiResponse = ApiResponse["rows"]
        # Initialize empty arrays for distances and durations
        distances = []
        durations = []

        for item in ApiResponse:
            # Initialize new inner lists for the current item
            current_distances = []
            current_durations = []
            
            for element in item["elements"]:
                if 'status' in element and element['status'] == 'ZERO_RESULTS':
                    # If the status is ZERO_RESULTS, set the distance and duration to null
                    current_distances.append(None)
                    current_durations.append(None)
                    continue
                if ('distance' not in element) or ('duration' not in element):
                    print(item["elements"])
                    raise Exception("Failed to retrieve data from the API : Unexpected response format got from google")
                else:
                    # Append values to the inner lists
                    current_distances.append(
                        element["distance"]["value"] / 1000  # Cast to Km
                    )
                    current_durations.append(
                        element["duration"]["value"] / 60  # Cast to minutes
                    )
                
            # Append the inner lists to the outer lists
            distances.append(current_distances)
            durations.append(current_durations)

        #return data
        return durations, distances
    
    @classmethod
    def getMatrices(cls,SourceCoordinates: List[Tuple[float, float]], DestinationCoordinates: List[Tuple[float, float]]):
        """

        Get the time and distance matrix between a list of coordinates

        Parameters:
        - coordinates (list of tuples): A list of coordinate tuples, where each tuple contains latitude and longitude as floats.

        Returns:
        - dict: A dictionary containing the time and distance matrices as lists of lists.

        Raises:
        - ValueError: If the number of coordinates is less than 2 or more than 25.
        - Exception: If the API request fails or the response is missing required data.
        """

        # Verify if the input is correct
        cls.validate_coordinates(SourceCoordinates)
        cls.validate_coordinates(DestinationCoordinates)

        # Turn the coordinates to a string
        formattedSourceCoordinates = cls.format_coordinates(SourceCoordinates)
        formattedDestinationCoordinates = cls.format_coordinates(DestinationCoordinates)

        # Make the API request

        # Generate the link
        url = f"{cls.BASE_URL}destinations={formattedDestinationCoordinates}&origins={formattedSourceCoordinates}&units=imperial&key={cls.TOKEN}"  

        # Send request
        dataResponse = cls.make_api_request(url)

        # Extract the data from the response
        
        time_matrix, distance_matrix = cls.parseResponse(dataResponse)

        #return data
        return time_matrix, distance_matrix
    