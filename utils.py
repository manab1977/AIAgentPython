from agno.vectordb.weaviate import Distance
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
#from sympy.plotting.experimental_lambdify import vectorized_lambdify

embedding_model=None
qdrant_client=None

def get_qdrant():
    global qdrant_client
    if qdrant_client is None:
        qdrant_client = QdrantClient(
        url="https://76a2afef-08bd-4b81-8553-7e2f9aa8426f.europe-west3-0.gcp.cloud.qdrant.io:6333",
        api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.sY0-eGf_pOq-Usuo5ztGGVBx23dg14a79m43sX1VIPw",
        )
    return qdrant_client


def get_embedding_model():
    global embedding_model
    if embedding_model is None:
        embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return embedding_model

def _ensure_collection_exists(collection_name:str):
    qdrant=get_qdrant()
    try:
        qdrant.get_collection(collection_name)
    except Exception as e:
        qdrant.create_collection(collection_name=collection_name,
                                 vectors_config=VectorParams(distance = Distance.COSINE,
                                                            size=int(get_embedding_model()
                                                                     .get_sentence_embedding_dimension())))


def ingest_stories(stories:list[str], collection_name:str):
    qdrant=get_qdrant()
    model=get_embedding_model()

    vectors = model.encode(stories)

    points=[]
    for i in range(len(vectors)):
        point = PointStruct(id=i+1, vector=vectors[i].tolist(), payload= {"text":stories[i]})
        points.append(point)

    _ensure_collection_exists(collection_name = collection_name)
    qdrant.upsert(collection_name=collection_name, points=points)


def get_method_to_search_inqdrant(collection_name:str):
    """
    This method returns a method which queries the vectorDB
    :param collection_name:
    :return:
    """
    def search_vector_db(query:str):
        """
        This function takes query as a string and performs a similarity searach in vector db
        :param query:
        :return: list of matching texts
        """
        vector = get_embedding_model().encode(query)
        search_results = get_qdrant().query_points(collection_name=collection_name,
                                                 query_vector=vector.tolist(), limit=3)
        results_text=[]
        for result in search_results:
            results_text.append(result.payload["text"])
        return results_text ##Important line

    return search_vector_db
