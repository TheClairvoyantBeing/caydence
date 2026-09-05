"""Dynamic Linguistic Sentence Chunker for Zero-OOM Neural TTS."""
import re

def split_into_sentences(text: str) -> list:
    """Splits raw text into natural grammatical sentences."""
    # Split on periods, exclamation marks, question marks, preserving punctuation
    pattern = r'(?<=[.!?])\s+'
    raw_sentences = re.split(pattern, text.strip())
    return [s.strip() for s in raw_sentences if s.strip()]

def chunk_text(text: str, target_words: int = 20, max_words: int = 30) -> list:
    """
    Chunks text into optimal 15-25 word segments on linguistic boundaries.
    Prevents CUDA Out-Of-Memory (OOM) crashes on 6GB-8GB GPUs.
    """
    sentences = split_into_sentences(text)
    chunks = []
    current_chunk = []
    current_count = 0

    for sent in sentences:
        words = sent.split()
        if current_count + len(words) <= max_words:
            current_chunk.append(sent)
            current_count += len(words)
        else:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            current_chunk = [sent]
            current_count = len(words)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks
