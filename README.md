# BTL NLP - Assignment 1 Skeleton

Repo này là skeleton code cho `Assignment 1` của môn NLP, tập trung vào 3 tác vụ:

1. `Tách mệnh đề`
2. `Phân cụm danh từ` theo IOB
3. `Phân tích phụ thuộc`

Hướng triển khai đã chốt:

- đầu vào mặc định: `input/raw_contracts_vi.txt`
- thư viện NLP chính: `underthesea`
- chiến lược:
  - `rule-based` cho chuẩn hóa và tách mệnh đề
  - `underthesea + hậu xử lý` cho NP chunking
  - `underthesea` cho dependency parsing

## Cấu trúc chính

```text
BTL_NLP/
├── input/
├── output/
├── src/
│   ├── io_utils.py
│   ├── normalize.py
│   ├── clause_splitter.py
│   ├── tokenizer.py
│   ├── np_chunker.py
│   ├── dependency_parser.py
│   └── pipeline_assignment1.py
├── pipeline_assignment1.py
├── docs/
│   └── assignment1_implementation_plan.md
└── requirements.txt
```

## Cài đặt

```bash
pip install -r requirements.txt
pip install "underthesea[deep]"
```

Ghi chú:

- `requirements.txt` hiện để `underthesea`.
- `dependency_parse` thường cần extra `deep`.
- Nếu mới nghiên cứu phần tokenization/chunking, có thể cài `underthesea` trước.

## Chạy pipeline

```bash
python3 pipeline_assignment1.py
```

Hoặc:

```bash
python3 -m src.pipeline_assignment1
```

## Output

Pipeline hiện tại sinh:

- `output/clauses.txt`
- `output/chunks.txt`
- `output/dependency.json`
- `output/debug/normalized.txt`
- `output/debug/paragraphs.txt`

## Luồng xử lý hiện tại

Pipeline trong [src/pipeline_assignment1.py](/home/khanh2k5/projects/BTL_NLP/src/pipeline_assignment1.py) đang chạy theo thứ tự:

1. Đọc `input/raw_contracts_vi.txt`
2. Chuẩn hóa text
3. Tách paragraph ứng viên
4. Tách thành các mệnh đề
5. Sinh `output/clauses.txt`
6. Dùng `underthesea.chunk` để tạo IOB cho `output/chunks.txt`
7. Dùng `underthesea.dependency_parse` để tạo `output/dependency.json`

## Các file chính

- [src/normalize.py](/home/khanh2k5/projects/BTL_NLP/src/normalize.py): chuẩn hóa văn bản và chọn các đoạn cần xử lý
- [src/clause_splitter.py](/home/khanh2k5/projects/BTL_NLP/src/clause_splitter.py): tách câu và tách mệnh đề
- [src/tokenizer.py](/home/khanh2k5/projects/BTL_NLP/src/tokenizer.py): adapter cho `underthesea`
- [src/np_chunker.py](/home/khanh2k5/projects/BTL_NLP/src/np_chunker.py): chuyển chunk phrase-level sang token-level IOB
- [src/dependency_parser.py](/home/khanh2k5/projects/BTL_NLP/src/dependency_parser.py): chuẩn hóa dependency output sang JSON
- [src/io_utils.py](/home/khanh2k5/projects/BTL_NLP/src/io_utils.py): đọc/ghi text và JSON
- [docs/assignment1_implementation_plan.md](/home/khanh2k5/projects/BTL_NLP/docs/assignment1_implementation_plan.md): kế hoạch triển khai chi tiết

## Roadmap nghiên cứu từng file

Đây là thứ tự nên đọc và sửa để học nhanh nhất, từ dễ đến phần quan trọng nhất.

### Bước 1: đọc toàn pipeline trước

Đọc [src/pipeline_assignment1.py](/home/khanh2k5/projects/BTL_NLP/src/pipeline_assignment1.py).

Mục tiêu:

- hiểu toàn bộ luồng input -> normalize -> clause split -> chunk -> dependency -> output
- biết mỗi module đang chịu trách nhiệm phần nào
- biết output nào là debug, output nào là sản phẩm cuối

Sau bước này bạn nên trả lời được:

- pipeline bắt đầu từ file nào
- đầu ra của mỗi bước là gì
- bước nào đang là baseline, bước nào cần tự hiện thực mạnh hơn

### Bước 2: nghiên cứu chuẩn hóa dữ liệu

Đọc [src/normalize.py](/home/khanh2k5/projects/BTL_NLP/src/normalize.py).

Mục tiêu:

- hiểu cách text thô được làm sạch
- hiểu tại sao phải bảo vệ số điều khoản như `1.1.`
- hiểu cách repo đang chọn paragraph ứng viên để đưa sang bước tách mệnh đề

Bạn nên tập trung vào:

- `normalize_text`
- `protect_legal_numbering`
- `should_skip_line`
- `extract_candidate_paragraphs`

Việc nên làm tiếp:

- sửa `should_skip_line` để không bỏ sót bullet hữu ích
- kiểm tra lại các heading như `ĐIỀU 1`, `3.1. Tiền thuê`
- cân nhắc giữ riêng các dòng bắt đầu bằng `-` hoặc `*`

### Bước 3: nghiên cứu tách mệnh đề

Đọc [src/clause_splitter.py](/home/khanh2k5/projects/BTL_NLP/src/clause_splitter.py).

Đây là file quan trọng nhất của Assignment 1.

Mục tiêu:

- hiểu cách tách câu hiện tại
- hiểu cách code đang dùng marker như `nếu`, `khi`, `đồng thời`
- hiểu giới hạn của heuristic hiện tại

Bạn nên tập trung vào:

- `split_sentences`
- `is_clause_like`
- `_split_on_markers`
- `split_into_clauses`

Việc nên làm tiếp:

- thay heuristic đơn giản bằng scoring heuristic
- xử lý `và/hoặc`
- tránh tách nhầm các cụm liệt kê như `thuế, phí, lệ phí`
- thêm bộ test tay cho 20-30 câu hợp đồng

### Bước 4: nghiên cứu adapter `underthesea`

Đọc [src/tokenizer.py](/home/khanh2k5/projects/BTL_NLP/src/tokenizer.py).

Mục tiêu:

- hiểu toàn bộ chỗ repo gọi `underthesea`
- biết nơi cần sửa nếu API thay đổi
- biết cách code báo lỗi khi thiếu thư viện hoặc thiếu extra `deep`

Bạn nên thử chạy riêng các hàm:

- `word_tokenize`
- `pos_tag`
- `chunk`
- `dependency_parse`

với một vài câu trong hợp đồng để xem output thật.

### Bước 5: nghiên cứu noun phrase chunking

Đọc [src/np_chunker.py](/home/khanh2k5/projects/BTL_NLP/src/np_chunker.py).

Mục tiêu:

- hiểu cách `underthesea.chunk` được chuyển về token-level IOB
- hiểu vì sao phải re-tokenize từng phrase
- phát hiện các lỗi chunking trên văn bản pháp lý

Bạn nên tập trung vào:

- `clause_to_iob_rows`
- `build_chunks_output`

Việc nên làm tiếp:

- kiểm tra `underthesea.chunk` có gán đúng cho `Bên A`, `Bên B` không
- sửa hậu xử lý cho các cụm dài như `Giấy chứng nhận quyền sử dụng đất`
- quyết định có xem các trạng ngữ thời gian dạng danh ngữ là NP hay không

### Bước 6: nghiên cứu dependency parsing

Đọc [src/dependency_parser.py](/home/khanh2k5/projects/BTL_NLP/src/dependency_parser.py).

Mục tiêu:

- hiểu cách output từ `underthesea.dependency_parse` được chuẩn hóa sang JSON
- hiểu cấu trúc mỗi `clause_id`
- biết chỗ cần log lỗi nếu parser chạy không ổn

Bạn nên tập trung vào:

- `parse_clause`
- `parse_clauses`

Việc nên làm tiếp:

- đối chiếu tokenization giữa `chunk` và `dependency_parse`
- kiểm tra lại `head` index trên output thật
- log các clause parse lỗi để sửa riêng

### Bước 7: xem phần ghi file và format output

Đọc [src/io_utils.py](/home/khanh2k5/projects/BTL_NLP/src/io_utils.py).

Mục tiêu:

- hiểu cách ghi `txt` và `json`
- hiểu format đầu ra cuối cùng

File này đơn giản nhưng quan trọng vì output nộp bài phải ổn định.

### Bước 8: quay lại tài liệu kế hoạch

Đọc [docs/assignment1_implementation_plan.md](/home/khanh2k5/projects/BTL_NLP/docs/assignment1_implementation_plan.md).

Mục tiêu:

- map lại code với kế hoạch tổng thể
- biết phần nào đã có skeleton
- biết phần nào còn là `TODO`

## Thứ tự nên bắt tay vào hiện thực

Nếu bạn muốn vừa học vừa làm, nên đi theo thứ tự này:

1. Chạy được pipeline.
2. Sửa `normalize.py`.
3. Sửa `clause_splitter.py`.
4. Kiểm tra output `clauses.txt`.
5. Kiểm tra `underthesea.chunk` trên 10-20 clause mẫu.
6. Sửa `np_chunker.py`.
7. Kiểm tra `chunks.txt`.
8. Tích hợp và kiểm tra `dependency_parse`.
9. Xem lại `dependency.json`.

## TODO quan trọng

1. Tinh chỉnh luật tách mệnh đề trong [src/clause_splitter.py](/home/khanh2k5/projects/BTL_NLP/src/clause_splitter.py).
2. Rà soát [src/normalize.py](/home/khanh2k5/projects/BTL_NLP/src/normalize.py) để không bỏ sót bullet hoặc heading hữu ích.
3. Kiểm tra lại output `underthesea.chunk` trên văn bản hợp đồng và sửa hậu xử lý NP trong [src/np_chunker.py](/home/khanh2k5/projects/BTL_NLP/src/np_chunker.py).
4. Xác nhận `dependency_parse` chạy ổn với Python và gói cài trong máy.
5. Bổ sung test tay cho từng bước để tránh sửa luật xong làm hỏng output cũ.

## Tài liệu liên quan

- kế hoạch triển khai chi tiết: [docs/assignment1_implementation_plan.md](/home/khanh2k5/projects/BTL_NLP/docs/assignment1_implementation_plan.md)
- đặc tả gốc: [_VIE__NLP_Specification.pdf](/home/khanh2k5/projects/BTL_NLP/_VIE__NLP_Specification.pdf)
