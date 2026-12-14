# PDF Translation Prep

Turns a text-based PDF into a translation-ready CSV: one sentence-like segment
per row, with page numbers, character/word counts and an empty `target_text`
column for the translator. Built as a learning/portfolio project with AI
assistance, based on a real translator workflow.

## Usage

```bash
pip install -r requirements.txt
python3 pdf_translation_prep.py input.pdf segments.csv
```

Output:

```csv
page,segment_id,source_text,char_count,word_count,target_text
1,1,Welcome to Kraków.,18,3,
1,2,The old town is beautiful.,26,5,
```

The tool also prints a summary (pages / segments / approximate words), which is
handy for a quick translation quote. Chinese, Japanese and Korean characters
are counted individually; Latin-script text is counted by words.

## Limitations

- Works on PDFs with a real text layer. Scanned/image-only PDFs need OCR
  first — the tool detects this and says so instead of producing empty output.
- Sentence splitting is rule-based, so abbreviations such as "e.g." may split
  a segment early. Segments are meant as a starting point for a human translator.

## Tests

```bash
python3 -m unittest -v
```

## 中文说明

把带文本层的 PDF 拆成逐句的 CSV（页码、句段编号、字数统计、待填译文列），
方便译者逐段翻译和报价估算。扫描件没有文本层，需要先 OCR，工具会明确提示。
