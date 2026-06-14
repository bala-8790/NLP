import re
import spacy

# Load spaCy model
nlp = spacy.load("en_core_web_sm")


def extract_entities(text):
    doc = nlp(text)

    entities = []

    # spaCy entities
    for ent in doc.ents:
        entities.append({
            "text": ent.text,
            "label": ent.label_
        })

    # Custom Order ID detection
    order_ids = re.findall(r'\bO\d{5,10}\b', text.upper())
    for oid in order_ids:
        entities.append({
            "text": oid,
            "label": "ORDER_ID"
        })

    # Email detection
    emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    for mail in emails:
        entities.append({
            "text": mail,
            "label": "EMAIL"
        })

    return entities


# Test
if __name__ == "__main__":
    text = "Track order O000123 for Bala in Amsterdam email bala@gmail.com"
    print(extract_entities(text))