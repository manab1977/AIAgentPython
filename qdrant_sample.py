from qdrant_client import QdrantClient

qdrant_client = QdrantClient(
    url="https://76a2afef-08bd-4b81-8553-7e2f9aa8426f.europe-west3-0.gcp.cloud.qdrant.io:6333",
    api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.sY0-eGf_pOq-Usuo5ztGGVBx23dg14a79m43sX1VIPw",
)

print(qdrant_client.get_collections())