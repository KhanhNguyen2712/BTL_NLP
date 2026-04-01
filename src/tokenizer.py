from .languages.vi.tokenizer import chunk
from .languages.vi.tokenizer import dependency_parse
from .languages.vi.tokenizer import pos_tag
from .languages.vi.tokenizer import sent_tokenize
from .languages.vi.tokenizer import word_tokenize

__all__ = ["sent_tokenize", "word_tokenize", "pos_tag", "chunk", "dependency_parse"]
