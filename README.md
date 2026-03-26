# BTL NLP - Assignment 1

Triển khai `Assignment 1` cho bài toán xử lý hợp đồng pháp lý tiếng Việt, gồm:

1. Tách mệnh đề
2. Phân cụm danh từ theo IOB
3. Phân tích phụ thuộc

## Cấu trúc chính

```text
BTL_NLP/
├── input/
├── output/
├── scripts/
├── src/
├── tests/
├── pipeline_assignment1.py
└── requirements.txt
```

## Thành phần đã hiện thực

- [src/normalize.py](/home/khanh2k5/projects/BTL_NLP/src/normalize.py): chuẩn hóa văn bản hợp đồng
- [src/clause_splitter.py](/home/khanh2k5/projects/BTL_NLP/src/clause_splitter.py): tách câu và tách mệnh đề
- [src/np_chunker.py](/home/khanh2k5/projects/BTL_NLP/src/np_chunker.py): chuyển output `underthesea.chunk` về token-level `B-NP/I-NP/O`
- [src/dependency_parser.py](/home/khanh2k5/projects/BTL_NLP/src/dependency_parser.py): chuẩn hóa output dependency về JSON
- [src/pipeline_assignment1.py](/home/khanh2k5/projects/BTL_NLP/src/pipeline_assignment1.py): pipeline end-to-end

## Cài đặt

```bash
pip install -r requirements.txt
pip install "underthesea[deep]"
```

## Chạy pipeline

Chạy toàn bộ Assignment 1:

```bash
python3 pipeline_assignment1.py
```

Hoặc:

```bash
python3 -m src.pipeline_assignment1
```

## Output

Pipeline sinh các file chính:

- `output/clauses.txt`
- `output/chunks.txt`
- `output/dependency.json`
- `output/debug/normalized.txt`
- `output/debug/paragraphs.txt`

## Test

Hiện có test cho logic noun phrase chunking:

```bash
python3 -m unittest tests.test_np_chunker -v
```

## Ghi chú

- Đầu vào mặc định: `input/raw_contracts_vi.txt`
- Noun phrase chunking dùng `underthesea` kết hợp hậu xử lý rule-based cho văn bản pháp lý
- Dependency parsing dùng `underthesea[deep]`
