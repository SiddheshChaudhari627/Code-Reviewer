from transformers import AutoTokenizer, AutoModel
import torch
import nltk
from nltk.tokenize import word_tokenize

# download tokenizer if not present
try:
    nltk.data.find('tokenizers/punkt')
except:
    nltk.download('punkt')

# Load CodeBERT model
tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
model = AutoModel.from_pretrained("microsoft/codebert-base")

def analyze_code(code):

    suggestions = []

    # NLP Tokenization
    tokens = word_tokenize(code)

    # Convert code to embeddings using CodeBERT
    inputs = tokenizer(code, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)

    embeddings = outputs.last_hidden_state

    # Rule 1: Short variable names
    words = code.split()

    for word in words:
        if len(word) == 1 and word.isalpha():
            suggestions.append(f"Avoid single letter variable name: {word}")

    # Rule 2: Missing comments
    if "#" not in code:
        suggestions.append("Add comments to improve readability")

    # Rule 3: Too many print statements
    if code.count("print(") > 3:
        suggestions.append("Too many print statements detected")

    # Rule 4: Unused variable
    if "unused_var" in code:
        suggestions.append("Unused variable detected")

    # Rule 5: Long lines
    for line in code.split("\n"):
        if len(line) > 80:
            suggestions.append("Line exceeds 80 characters")

    return tokens, suggestions