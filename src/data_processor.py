import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import re

# Download NLTK data
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class DataProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()

    def load_data(self):
        """Loads data from CSV."""
        try:
            # Try loading with default settings
            df = pd.read_csv(self.file_path)
            return df
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return pd.DataFrame()

    def clean_text(self, text):
        """
        Preprocesses text:
        1. Lowercase
        2. Remove URLs
        3. Remove special characters/punctuation
        4. Remove stopwords
        5. Stemming
        """
        if not isinstance(text, str):
            return ""

        # Lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove punctuation/special chars (keep words only)
        text = re.sub(r'[^\w\s]', '', text)
        
        # Tokenize (simple split)
        tokens = text.split()
        
        # Remove stopwords and stem
        filtered_tokens = [
            self.stemmer.stem(word) 
            for word in tokens 
            if word not in self.stop_words
        ]
        
        return " ".join(filtered_tokens)

    def process_data(self):
        """Loads and processes the data, returning a list of dictionaries for indexing."""
        df = self.load_data()
        
        if df.empty:
            return []

        # Ensure we have the necessary columns or fill NaNs
        df['status_message'] = df['status_message'].fillna('')
        
        # Create a new column with processed text for better search
        df['processed_text'] = df['status_message'].apply(self.clean_text)
        
        # Convert date column to acceptable format
        if 'status_published' in df.columns:
             df['status_published'] = pd.to_datetime(df['status_published'], errors='coerce')

        # Fill numeric NaNs with 0 and clean strings (e.g. "1,000" -> 1000)
        numeric_cols = ['num_reactions', 'num_comments', 'num_shares', 
                        'num_likes', 'num_loves', 'num_wows', 
                        'num_hahas', 'num_sads', 'num_angrys']
        
        for col in numeric_cols:
            if col in df.columns:
                # Force to string, remove commas, then to numeric
                df[col] = df[col].astype(str).str.replace(',', '', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # Convert to records (list of dicts)
        records = df.to_dict(orient='records')
        
        # Handle datetime serialization for interaction with ES later matches standard ISO
        valid_records = []
        for record in records:
            # Handle date
            if 'status_published' in record and not pd.isnull(record['status_published']):
                try:
                    record['status_published'] = record['status_published'].isoformat()
                except:
                    del record['status_published']
            elif 'status_published' in record:
                del record['status_published']
                
            valid_records.append(record)

        return valid_records

if __name__ == "__main__":
    # Test run
    processor = DataProcessor("data/Facebook posts by DonaldTrump.csv")
    data = processor.process_data()
    print(f"Processed {len(data)} records.")
    if len(data) > 0:
        print("Sample record:", data[0])
