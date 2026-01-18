from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import pytesseract
from PIL import Image
import io
import re
from docx import Document
from odf.opendocument import OpenDocumentText
from odf.text import P
import tempfile
import os
import json
from pydantic import BaseModel


HINDI_LANG = 'hin'


PORT = 8000

# Creating FastAPI app
app = FastAPI(title="Hindi OCR Portal")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DownloadRequest(BaseModel):
    """Request model for download endpoint"""
    text: str
    format: str = "docx"


def calculate_statistics(text):
    """Calculate statistics: words, sentences, characters, average word length - Uses regex"""
    if not text or not text.strip():
        return {
            'words': 0,
            'sentences': 0,
            'characters': 0,
            'average_word_length': 0
        }
    
    text = text.strip()
    
    # Count characters
    characters = len(text)
    
    # Count words using regex (split by whitespace)
    # Pattern: one or more non-whitespace characters
    words = re.findall(r'\S+', text)
    word_count = len(words)
    
    # Count sentences using regex (split by punctuation)
    # Pattern: sentence ending punctuation (including Hindi ।)
    sentences = re.split(r'[.!?।]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    sentence_count = len(sentences)
    
    # Calculate average word length
    if word_count > 0:
        total_chars = sum(len(word) for word in words)
        avg_word_length = total_chars / word_count
    else:
        avg_word_length = 0
    
    return {
        'words': word_count,
        'sentences': sentence_count,
        'characters': characters,
        'average_word_length': round(avg_word_length, 2)
    }


@app.get("/")
async def root():
    """Serve the main HTML page"""
    return FileResponse('index.html')


@app.get("/index.html")
async def index():
    """Serve the main HTML page"""
    return FileResponse('index.html')


@app.get("/style.css")
async def get_css():
    """Serve CSS file"""
    return FileResponse('style.css', media_type='text/css')


@app.get("/script.js")
async def get_js():
    """Serve JavaScript file"""
    return FileResponse('script.js', media_type='application/javascript')


@app.post("/process")
async def process_ocr(image: UploadFile = File(...)):
    """
    Process uploaded image with Tesseract OCR (Hindi)
    Uses regex for pattern matching in statistics
    """
    try:
        # Validate file type using regex pattern
        # Pattern: image file extensions
        image_pattern = re.compile(r'\.(png|jpg|jpeg|gif|bmp|tiff)$', re.IGNORECASE)
        if not image_pattern.search(image.filename):
            raise HTTPException(status_code=400, detail="Invalid image file type")
        
        # Read image data
        image_data = await image.read()
        
        if not image_data:
            raise HTTPException(status_code=400, detail="Empty file")
        
        # Open image
        image_obj = Image.open(io.BytesIO(image_data))
        
        # Perform OCR with Hindi language (hardcoded)
        extracted_text = pytesseract.image_to_string(image_obj, lang=HINDI_LANG)
        
        # Calculate statistics using regex
        stats = calculate_statistics(extracted_text)
        
        # Return response
        return {
            'text': extracted_text,
            'stats': stats
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")


@app.post("/download")
async def download_file(request: DownloadRequest):
    """Create and send .docx or .odt file"""
    try:
        text = request.text
        format_type = request.format.lower()
        
        if not text:
            raise HTTPException(status_code=400, detail="No text provided")
        
        # Validate format using regex
        # Pattern: docx or odt
        format_pattern = re.compile(r'^(docx|odt)$', re.IGNORECASE)
        if not format_pattern.match(format_type):
            format_type = 'docx'
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'.{format_type}')
        
        # Create document based on format
        if format_type == 'docx':
            doc = Document()
            paragraphs = text.split('\n')
            for para in paragraphs:
                if para.strip():
                    doc.add_paragraph(para)
            doc.save(temp_file.name)
            media_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        
        else:  # odt
            doc = OpenDocumentText()
            paragraphs = text.split('\n')
            for para in paragraphs:
                if para.strip():
                    doc.text.addElement(P(text=para))
            doc.save(temp_file.name)
            media_type = 'application/vnd.oasis.opendocument.text'
        
        # Return file
        return FileResponse(
            temp_file.name,
            media_type=media_type,
            filename=f'extracted_text.{format_type}',
            background=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating file: {str(e)}")


if __name__ == '__main__':
    import uvicorn
    print(f"Server running at http://localhost:{PORT}/")
    print(f"Open index.html in your browser")
    print("Press CTRL+C to stop")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
