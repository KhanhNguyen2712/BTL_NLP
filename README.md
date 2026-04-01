# BTL NLP - Assignment 1

Pipeline xử lý hợp đồng pháp lý cho cả tiếng Việt và tiếng Anh.

## Phạm vi

Assignment 1 gồm 3 tác vụ:

1. Clause splitting
2. Noun phrase chunking theo IOB
3. Dependency parsing

## Kiến trúc

- `vi`: `underthesea` + heuristic tiếng Việt
- `en`: `nltk` cho preprocessing/chunking, `spaCy` cho dependency parsing
- orchestration chung nằm trong `src/pipeline/`

## Cài đặt

```bash
pip install -r requirements.txt
pip install "underthesea[deep]"
python -m spacy download en_core_web_sm
```

Tài nguyên NLTK cần có:

```python
import nltk
nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("averaged_perceptron_tagger_eng")
```

## Chạy pipeline

Mặc định chạy cả hai ngôn ngữ:

```bash
python3 pipeline_assignment1.py
```

Chạy riêng từng ngôn ngữ:

```bash
python3 pipeline_assignment1.py --langs vi
python3 pipeline_assignment1.py --langs en
```

Ghi đè input:

```bash
python3 pipeline_assignment1.py \
  --langs vi,en \
  --input-vi input/raw_contracts_vi.txt \
  --input-en input/raw_contracts_en.txt \
  --output-dir output
```

## Output

Output được tách theo ngôn ngữ:

```text
output/
  vi/
    clauses.txt
    chunks.txt
    dependency.json
    debug/
  en/
    clauses.txt
    chunks.txt
    dependency.json
    debug/
```

## Test

```bash
python3 -m unittest discover -s tests -v
```
