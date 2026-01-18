# Hindi OCR Portal - FastAPI Version

A simple, easy-to-understand Hindi OCR portal using Tesseract with FastAPI. Uses regex for pattern matching.

## Features

- 📸 Upload image with Hindi text
- 🔤 Extract text using Tesseract OCR (Hindi language)
- 📊 Display statistics: words, sentences, characters, average word length
- 💾 Download extracted text as .docx or .odt

## Requirements

1. **Python 3.8+**
2. **Tesseract OCR** with Hindi language support

### Installing Tesseract OCR

**Windows:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install and note the path (usually `C:\Program Files\Tesseract-OCR`)
3. Install Hindi language data when prompted

**Linux:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-hin
```

**macOS:**
```bash
brew install tesseract
brew install tesseract-lang  # includes Hindi
```

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. **IMPORTANT - Install Hindi Language Data:**
   - Download `hin.traineddata` from: https://github.com/tesseract-ocr/tessdata/raw/main/hin.traineddata
   - Copy it to: `C:\Program Files\Tesseract-OCR\tessdata\`
   - See `INSTALL_HINDI.md` for detailed instructions

3. **IMPORTANT**: If Tesseract is not in your system PATH, edit `server.py`:
   - Find line with `import pytesseract`
   - Add this line after it:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

## Usage

1. Start the server:
```bash
python server.py
```

2. Open your browser and go to:
```
http://localhost:8000
```

3. Upload an image with Hindi text (minimum 20 lines with 5 different fonts, font-size 11)

4. Click "Extract Text (हिंदी)" to process

5. View results and download as .docx or .odt

## Project Structure

```
tesseract-OCR/
├── server.py          # FastAPI server
├── index.html         # HTML file
├── style.css          # CSS styles (separate file)
├── script.js          # JavaScript code (separate file)
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Code Explanation

### server.py
- Uses FastAPI (modern, fast Python web framework)
- Uses regex for pattern matching:
  - File type validation using regex patterns
  - Word and sentence counting using regex
  - Format validation using regex
- Has 3 main endpoints:
  1. `POST /process` - Processes image with OCR (Hindi)
  2. `POST /download` - Creates .docx or .odt files
  3. `calculate_statistics()` - Counts words, sentences, characters using regex

### Frontend Files
- `index.html` - HTML structure
- `style.css` - All CSS styles (separate file)
- `script.js` - All JavaScript code (separate file)

## Notes

- Language is hardcoded to Hindi ('hin')
- Server runs on port 8000
- Simple code - easy to understand and modify
