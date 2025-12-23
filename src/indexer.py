from elasticsearch import Elasticsearch, helpers
from data_processor import DataProcessor
import os
from datetime import datetime

# ElasticSearch Configuration
ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
INDEX_NAME = "trump_posts"

class Indexer:
    def __init__(self):
        self.es = Elasticsearch(ES_HOST)
        
    def create_index(self):
        """Creates the index with specific mappings."""
        mapping = {
            "mappings": {
                "properties": {
                    "status_message": {"type": "text", "analyzer": "standard"},
                    "processed_text": {"type": "text", "analyzer": "standard"},
                    "link_name": {"type": "text"},
                    "status_type": {"type": "keyword"},
                    "status_link": {"type": "keyword"},
                    "status_published": {"type": "date"},
                    "num_reactions": {"type": "integer"},
                    "num_comments": {"type": "integer"},
                    "num_shares": {"type": "integer"},
                    "num_likes": {"type": "integer"},
                    "num_loves": {"type": "integer"},
                    "num_wows": {"type": "integer"},
                    "num_hahas": {"type": "integer"},
                    "num_sads": {"type": "integer"},
                    "num_angrys": {"type": "integer"}
                }
            }
        }
        
        if self.es.indices.exists(index=INDEX_NAME):
            print(f"Index {INDEX_NAME} already exists.")
        else:
            self.es.indices.create(index=INDEX_NAME, body=mapping)
            print(f"Created index {INDEX_NAME}.")

    def delete_index(self):
        """Deletes the index."""
        if self.es.indices.exists(index=INDEX_NAME):
            self.es.indices.delete(index=INDEX_NAME)
            print(f"Deleted index {INDEX_NAME}.")

    def index_data(self, data):
        """Bulk indexes data into ElasticSearch."""
        if not data:
            print("No data to index.")
            return

        actions = [
            {
                "_index": INDEX_NAME,
                "_source": record
            }
            for record in data
        ]
        
        try:
            success, failed = helpers.bulk(self.es, actions, stats_only=True)
            print(f"Indexed {success} documents. Failed: {failed}")
        except helpers.BulkIndexError as e:
            print(f"Bulk indexing failed with {len(e.errors)} errors.")
            # Print the first error to understand the issue
            if len(e.errors) > 0:
                print("First error details:")
                print(e.errors[0])

    def search(self, query_text=None, filters=None, size=10):
        """
        Executes a search query.
        
        Args:
            query_text (str): The text to search for.
            filters (dict): Dictionary of filters (e.g., {'status_type': 'video', 'num_likes': {'gte': 100}})
            size (int): Number of results to return.
        """
        must_clauses = []
        
        if query_text:
            # Search in both raw message and processed text
            must_clauses.append({
                "multi_match": {
                    "query": query_text,
                    "fields": ["status_message", "processed_text"],
                    "fuzziness": "AUTO"
                }
            })
        else:
            must_clauses.append({"match_all": {}})

        filter_clauses = []
        if filters:
            for key, value in filters.items():
                if isinstance(value, dict): # Range query
                    filter_clauses.append({"range": {key: value}})
                else: # Term query
                    filter_clauses.append({"term": {key: value}})

        body = {
            "query": {
                "bool": {
                    "must": must_clauses,
                    "filter": filter_clauses
                }
            },
            "size": size
        }

        return self.es.search(index=INDEX_NAME, body=body)

    def find_similar(self, text, size=5):
        """
        Finds similar documents using More Like This query.
        """
        body = {
            "query": {
                "more_like_this": {
                    "fields": ["status_message", "processed_text"],
                    "like": text,
                    "min_term_freq": 1,
                    "max_query_terms": 12
                }
            },
            "size": size
        }
        return self.es.search(index=INDEX_NAME, body=body)

    def delete_document(self, doc_id):
        """Deletes a document from the index by its ID."""
        try:
            self.es.delete(index=INDEX_NAME, id=doc_id)
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

if __name__ == "__main__":
    # Setup
    processor = DataProcessor("data/Facebook posts by DonaldTrump.csv")
    print("Processing data...")
    records = processor.process_data()
    
    indexer = Indexer()
    
    # Check if we can connect
    if indexer.es.ping():
        print("Connected to ElasticSearch.")
        print("Deleting old index...")
        indexer.delete_index()
        indexer.create_index()
        print("Indexing data...")
        indexer.index_data(records)
    else:
        print("Could not connect to ElasticSearch. Make sure it is running.")
