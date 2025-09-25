# PDF Header Remover

A small Python utility to remove headers from PDFs using PyMuPDF (fitz). Supports auto-detection, fixed redaction band, and cropping.

- Author: ELMACHHOUNE
- GitHub: https://github.com/ELMACHHOUNE

## Requirements

- Python 3.8+
- Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

- Auto-detect and remove headers:

```bash
python remove_pdf_header.py input.pdf output.pdf --mode auto
```

- Fixed band redaction (0.75 inch):

```bash
python remove_pdf_header.py input.pdf output.pdf --mode band --header-pt 54
```

- Crop top (1 inch):

```bash
python remove_pdf_header.py input.pdf output.pdf --mode crop --header-pt 72
```

- Metric support:

```bash
python remove_pdf_header.py input.pdf output.pdf --mode band --header-mm 20
```

- Tune auto-detect region (default 0.12 = top 12%):

```bash
python remove_pdf_header.py input.pdf output.pdf --mode auto --top-percent 0.12
```

Notes:

- Redaction modes (“auto” and “band”) paint over headers; “crop” permanently trims page bounds.
- Output is optimized with garbage collection and compression.

## License

MIT License

Copyright (c) 2025 ELMACHHOUNE

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
