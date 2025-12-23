# TrASH - Trump Automated Search Hub

> **Πανεπιστημιακή Εργασία** - Ανάκτηση και Εξόρυξη Πληροφοριών

**Φοιτητές:**
- Μελέτης Γκίκας Πέππας (2022202000046)
- Ιωάννης Κολοβός (2022202000093)

## Περιγραφή Έργου

Το **TrASH** (Trump Automated Search Hub) είναι μια μηχανή αναζήτησης που επιτρέπει την αποθήκευση, εύρεση και αναζήτηση των Facebook posts του Donald Trump. Η εφαρμογή αναπτύχθηκε στο πλαίσιο του μαθήματος "Ανάκτηση και Εξόρυξη Πληροφοριών".

### Τι Προβλήματα Λύνει

- **Εύρεση Κειμένων**: Αποθηκεύει ~4.000 posts σε μια βάση δεδομένων βελτιστοποιημένη για αναζήτηση
- **Γρήγορη Αναζήτηση**: Υποστηρίζει Boolean queries (AND, OR, NOT), αναζήτηση φράσεων και φίλτρα
- **Εύρεση Παρόμοιων**: Βρίσκει posts με παραπλήσιο περιεχόμενο χρησιμοποιώντας "More Like This"
- **Προεπεξεργασία Κειμένου**: Εφαρμόζει stemming, αφαίρεση stopwords και καθαρισμό δεδομένων

### Τεχνολογίες

| Τεχνολογία | Χρήση |
|------------|-------|
| **Python 3.x** | Γλώσσα υλοποίησης |
| **ElasticSearch 8.11** | NoSQL βάση για ευρετηρίαση και αναζήτηση (βασισμένη στο Apache Lucene) |
| **Streamlit** | Web UI framework |
| **NLTK** | Natural Language Processing (stopwords, stemming) |
| **Pandas** | Επεξεργασία CSV δεδομένων |
| **Docker** | Containerization του ElasticSearch |

### Αρχιτεκτονική

```
CSV Data (4000 posts)
       v
Data Processor (Python/NLTK) --> Καθαρισμός, Stemming, Tokenization
       v
ElasticSearch (Docker) --> Αποθήκευση & Ευρετηρίαση
       v
Streamlit UI (Web Browser) --> Αναζήτηση & Εμφάνιση αποτελεσμάτων
```

---

# Οδηγίες Εγκατάστασης

## Προαπαιτούμενα
- **Python 3.8+**
- **Docker** (για το ElasticSearch)

## Εγκατάσταση

1.  **Δημιουργία Virtual Environment**:
    ```bash
    # Δημιουργία venv
    python -m venv venv
    
    # Ενεργοποίηση venv (Windows)
    .\venv\Scripts\activate
    
    # Ενεργοποίηση venv (Linux/Mac)
    source venv/bin/activate
    ```

2.  **Εγκατάσταση Βιβλιοθηκών Python**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Εκκίνηση ElasticSearch (Docker)**:
    ```bash
    docker compose up -d
    ```

4.  **Εισαγωγή Δεδομένων (Indexing)**:
    Εκτελέστε το script για να φορτωθούν τα δεδομένα στο ElasticSearch (ή κάντε το μέσω του Web UI)
    ```bash
    python src/indexer.py
    ```

## Εκτέλεση της Εφαρμογής

Εκκινήστε την web εφαρμογή με Streamlit:
```bash
streamlit run src/app.py
```

Η εφαρμογή θα ανοίξει αυτόματα στον browser στη διεύθυνση `http://localhost:8501`.
