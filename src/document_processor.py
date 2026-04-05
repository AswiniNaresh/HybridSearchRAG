"""Document processor for loading and preprocessing PDF files with NLTK."""

import os
import re
import logging
from pathlib import Path
from typing import List, Dict, Tuple
import nltk
nltk.download('punkt_tab')
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import WordNetLemmatizer
from PyPDF2 import PdfReader
from src.config import (
    DATA_FOLDER,
    PDF_FILE,
    MIN_CHUNK_SIZE,
    MAX_CHUNK_SIZE,
    CHUNK_OVERLAP,
    NLTK_STOP_WORDS_LANG,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK resources
def download_nltk_resources():
    """Download required NLTK resources."""
    resources = ["punkt", "stopwords", "wordnet", "averaged_perceptron_tagger"]
    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
        except Exception as e:
            logger.warning(f"Could not download {resource}: {e}")


class DocumentProcessor:
    """Process and chunk documents with NLTK preprocessing."""

    def __init__(self):
        """Initialize the document processor."""
        download_nltk_resources()
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words(NLTK_STOP_WORDS_LANG))
        self.pdf_path = os.path.join(DATA_FOLDER, PDF_FILE)
        logger.info(f"DocumentProcessor initialized with PDF: {self.pdf_path}")

    def extract_text_from_pdf(self) -> str:
        """Extract text from PDF file."""
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")

        logger.info(f"Extracting text from {self.pdf_path}")
        text = ""
        try:
            with open(self.pdf_path, "rb") as pdf_file:
                pdf_reader = PdfReader(pdf_file)
                num_pages = len(pdf_reader.pages)
                logger.info(f"PDF has {num_pages} pages")

                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text()
                    if (page_num + 1) % 10 == 0:
                        logger.info(f"Extracted {page_num + 1}/{num_pages} pages")

            logger.info(f"Total extracted text length: {len(text)} characters")
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise

        return text

    def clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r"[^\w\s\.\,\!\?\-]", "", text)
        # Convert to lowercase
        text = text.lower()
        return text.strip()

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text with NLTK techniques:
        - Tokenization
        - Lowercasing
        - Stop word removal
        - Lemmatization
        """
        # Clean text first
        text = self.clean_text(text)

        # Sentence tokenization
        sentences = sent_tokenize(text)
        processed_sentences = []

        for sentence in sentences:
            # Word tokenization
            tokens = word_tokenize(sentence)

            # Remove stop words and lemmatize
            processed_tokens = []
            for token in tokens:
                if token.lower() not in self.stop_words and len(token) > 1:
                    lemmatized = self.lemmatizer.lemmatize(token.lower())
                    processed_tokens.append(lemmatized)

            if processed_tokens:
                processed_sentences.append(" ".join(processed_tokens))

        return " ".join(processed_sentences)

    def chunk_text(self, text: str) -> List[Dict[str, str]]:
        """
        Chunk text into overlapping chunks of appropriate size.
        Returns list of dictionaries with 'text' and 'metadata'.
        """
        logger.info("Starting text chunking...")

        # Preprocess entire text first
        #processed_text = self.preprocess_text(text)
        processed_text = text

        # Split by sentences for better semantic chunking
        sentences = sent_tokenize(processed_text)
        chunks = []
        current_chunk = ""
        chunk_id = 0

        for sentence in sentences:
            if len(current_chunk) + len(sentence) < MAX_CHUNK_SIZE:
                current_chunk += " " + sentence
            else:
                if len(current_chunk) > MIN_CHUNK_SIZE:
                    chunks.append(
                        {
                            "text": current_chunk.strip(),
                            "chunk_id": chunk_id,
                            "size": len(current_chunk),
                        }
                    )
                    chunk_id += 1

                # Overlap: keep last sentence from previous chunk
                current_chunk = sentence

        # Add remaining chunk
        if len(current_chunk) > MIN_CHUNK_SIZE:
            chunks.append(
                {
                    "text": current_chunk.strip(),
                    "chunk_id": chunk_id,
                    "size": len(current_chunk),
                }
            )

        logger.info(f"Created {len(chunks)} chunks")
        logger.info(
            f"Average chunk size: {sum(c['size'] for c in chunks) / len(chunks):.0f} characters"
            if chunks
            else "No chunks created"
        )

        return chunks

    def process_document(self) -> List[Dict[str, str]]:
        """
        Complete pipeline: extract -> clean -> preprocess -> chunk.
        """
        logger.info("Starting document processing pipeline...")

        # Extract text from PDF
        raw_text = self.extract_text_from_pdf()

        # Chunk the text
        chunks = self.chunk_text(raw_text)

        logger.info(f"Document processing completed. Created {len(chunks)} chunks.")
        return chunks
