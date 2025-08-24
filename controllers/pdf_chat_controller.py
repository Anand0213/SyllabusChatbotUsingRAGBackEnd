import io
import gridfs
from flask import request, jsonify
from bson import ObjectId
from PyPDF2 import PdfReader
from transformers import pipeline, GPT2Tokenizer
from sentence_transformers import SentenceTransformer, util
import cachetools

# Initialize Hugging Face models
text_generator = pipeline("text-generation", model="EleutherAI/gpt-neo-1.3B")
tokenizer = GPT2Tokenizer.from_pretrained("gpt2")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Cache setup: store PDF text and embeddings
pdf_cache = cachetools.LRUCache(maxsize=100)

def extract_text_from_pdf(pdf_data):
    pdf_reader = PdfReader(pdf_data)
    text = "".join(page.extract_text() for page in pdf_reader.pages if page.extract_text())
    return text

def chunk_text(text, chunk_size=500, overlap=100):
    words = text.split()
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size - overlap)]
    return chunks

def truncate_text_to_fit_model(text, max_tokens):
    tokens = tokenizer.encode(text)
    return tokenizer.decode(tokens[:max_tokens])

def chat_with_pdf(db):
    try:
        # Get request data
        data = request.get_json()
        syllabus_id = data.get("syllabus_id")
        question = data.get("question")

        if not syllabus_id or not question:
            return jsonify({"error": "Missing syllabus_id or question"}), 400

        # Initialize variables
        text, chunks, chunk_embeddings = "", [], []

        # Check cache for syllabus text and embeddings
        if syllabus_id in pdf_cache:
            text, chunk_embeddings = pdf_cache[syllabus_id]
        else:
            # Fetch PDF from the database
            fs = gridfs.GridFS(db)
            syllabus = db.syllabi.find_one({"_id": ObjectId(syllabus_id)})
            if not syllabus or 'pdf_file_id' not in syllabus:
                return jsonify({"error": "Syllabus not found or no PDF file associated"}), 404

            pdf_file_id = syllabus['pdf_file_id']
            pdf_file = fs.get(ObjectId(pdf_file_id))
            pdf_data = io.BytesIO(pdf_file.read())
            text = extract_text_from_pdf(pdf_data)

            if not text:
                return jsonify({"error": "Failed to extract text from PDF"}), 500

            # Chunk text and calculate embeddings
            chunks = chunk_text(text)
            chunk_embeddings = [embedding_model.encode(chunk) for chunk in chunks]

            # Cache the results
            pdf_cache[syllabus_id] = (text, chunk_embeddings)

        # Calculate similarity
        question_embedding = embedding_model.encode(question)
        similarities = [util.cos_sim(question_embedding, chunk).item() for chunk in chunk_embeddings]
        most_relevant_index = similarities.index(max(similarities))
        context = chunks[most_relevant_index]

        # Truncate context and generate response
        max_context_tokens = 800
        truncated_context = truncate_text_to_fit_model(context, max_context_tokens)
        total_tokens = len(tokenizer.encode(truncated_context)) + len(tokenizer.encode(question))

        if total_tokens > 1024:
            truncated_context = truncate_text_to_fit_model(truncated_context, 1024 - len(tokenizer.encode(question)))

        # Generate text response
        response = text_generator(
            f"Based on the following context: {truncated_context} Answer the question: {question}",
            max_new_tokens=50,
            num_return_sequences=1
        )

        answer = response[0]["generated_text"]
        print(response)
        return jsonify({"answer": answer}), 200
    except Exception as e:
        return jsonify({"error": "Failed to chat with the PDF", "details": str(e)}), 500
