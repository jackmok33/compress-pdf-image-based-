# PDF Compressor

A simple yet effective PDF compressor with a graphical user interface that allows you to select a target compression percentage.

## Features

- **Easy-to-use GUI**: Simple interface built with tkinter
- **Adjustable Compression**: Select compression level from 10% to 100% of original file size
- **Image Optimization**: Automatically compresses images within the PDF
- **Real-time Feedback**: See original and compressed file sizes
- **Cross-platform**: Works on Windows, macOS, and Linux

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

3. On macOS, ensure Ghostscript is installed (optional but recommended):

```bash
brew install ghostscript
```

On Linux:

```bash
sudo apt-get install ghostscript
```

## Usage

1. Run the application:

```bash
python src/gui.py
```

Or use the virtual environment:

```bash
.venv/bin/python src/gui.py
```

2. Click "Browse" to select a PDF file
3. Use the slider to choose your desired compression level:
   - **100%**: No compression (original quality/size)
   - **50%**: Medium compression (significant size reduction, visible quality loss)
   - **10%**: Maximum compression (very small file, noticeable quality loss)
4. Click "Compress PDF" to start the compression
5. The compressed file will be saved in the same directory as the original with "\_compressed" suffix

## Requirements

- Python 3.8+
- pypdf (for PDF manipulation)
- Pillow (for image processing)
- pdf2image (for rendering PDF pages as images)
- Ghostscript (optional, for enhanced compression on macOS/Linux)

## How it Works

The compressor uses multiple methods for effective compression:

1. **Primary Method - Image Rendering**: Converts PDF pages to images at reduced DPI, then rebuilds the PDF with JPEG compression
   - 50% compression = 150 DPI + ~35% JPEG quality
   - 10% compression = 72 DPI + ~7% JPEG quality

2. **Fallback Method - Ghostscript**: Uses Ghostscript's PDF optimization if available

3. **Final Fallback - Direct Image Compression**: Extracts and recompresses embedded images within the PDF

This approach ensures significant file size reduction while maintaining readability.

## Notes

- **Compression Quality**: Lower percentages result in smaller files but visible quality loss in images
- **Text Preservation**: Text content is preserved but may appear slightly pixelated at very low compression levels
- **Processing Time**: Larger PDFs may take a few seconds to compress due to image rendering
- **Effectiveness**: Most effective on PDFs with many images; text-heavy PDFs see modest compression

## Performance

- 12MB PDF at 50% compression → typically 1-4MB (depending on content)
- 19-page image-heavy PDF → significant reduction expected
- Processing time varies with PDF size and your system's CPU speed

## Troubleshooting

- **"No module named pdf2image"**: Make sure to install dependencies with `pip install -r requirements.txt` from the virtual environment
- **Slow compression**: This is normal for large PDFs. The compression happens in the background with a progress bar
- **Similar file size**: If your PDF is mostly text, compression will be less effective
- \*\*Ensure your PDF file is not corrupted before compressing
- Some PDFs with specific formatting may not compress as expected

## License

MIT
