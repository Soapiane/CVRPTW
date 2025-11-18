from interfaces.SplitterStrategyInterface import SplitterStrategyInterface
from scipy.spatial.distance import pdist
from scipy.cluster.hierarchy import linkage, fcluster
import numpy as np

class DynamicPCSplitter(SplitterStrategyInterface):

    MAX_DISTANCE = 40

    CLUSTERING_METHOD = 'average'

    @classmethod
    def getClusters(cls,coordinates):
        distances = pdist(coordinates)

        # Clustering hiérarchique avec la méthode 'average'
        encodedHClustering = linkage(distances, method=cls.CLUSTERING_METHOD)

        # Détermination des clusters avec le critère de distance maximale
        clusterLabels = fcluster(encodedHClustering, cls.MAX_DISTANCE, criterion='distance')

        return clusterLabels.tolist()