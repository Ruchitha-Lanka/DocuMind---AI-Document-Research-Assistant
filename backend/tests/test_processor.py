from app.services.document_processor import split_text

text = "Python is a programming language. " * 100
chunks = split_text(text)
print("Total chunks:", len(chunks))
for i, chunk in enumerate(chunks):
    print(f"\nChunk {i+1}:")
    print(chunk[:100])
