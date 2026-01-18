let selectedFile = null;
let extractedText = '';

// File selection handler
document.getElementById('imageInput').addEventListener('change', function(e) {
    selectedFile = e.target.files[0];
    if (selectedFile) {
        document.getElementById('uploadBox').innerHTML = '<p>Selected: ' + selectedFile.name + '</p>';
        document.getElementById('processBtn').disabled = false;
    }
});

// Process image with OCR
async function processImage() {
    if (!selectedFile) return;

    // Show loading, hide results
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';

    // Create form data
    let formData = new FormData();
    formData.append('image', selectedFile);
    formData.append('language', 'hin'); // Hindi language

    try {
        // Send to server
        let response = await fetch('http://localhost:8000/process', {
            method: 'POST',
            body: formData
        });

        let data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        // Display results
        extractedText = data.text || '';
        document.getElementById('extractedText').value = extractedText;
        
        // Update statistics
        document.getElementById('words').textContent = data.stats.words || 0;
        document.getElementById('sentences').textContent = data.stats.sentences || 0;
        document.getElementById('characters').textContent = data.stats.characters || 0;
        document.getElementById('avgLength').textContent = data.stats.average_word_length || 0;

        // Show results
        document.getElementById('results').style.display = 'block';

    } catch (error) {
        document.getElementById('error').textContent = 'Error: ' + error.message;
        document.getElementById('error').style.display = 'block';
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// Download functions
async function downloadDocx() {
    await downloadFile('docx');
}

async function downloadOdt() {
    await downloadFile('odt');
}

async function downloadFile(format) {
    if (!extractedText) {
        alert('No text to download');
        return;
    }

    try {
        let response = await fetch('http://localhost:8000/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: extractedText, format: format })
        });

        if (!response.ok) throw new Error('Download failed');

        let blob = await response.blob();
        let url = window.URL.createObjectURL(blob);
        let a = document.createElement('a');
        a.href = url;
        a.download = 'extracted_text.' + format;
        a.click();
        window.URL.revokeObjectURL(url);

    } catch (error) {
        alert('Error downloading file: ' + error.message);
    }
}
