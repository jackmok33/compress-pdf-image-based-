"""PDF compression logic"""
import os
import io
import subprocess
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pdf2image import convert_from_path
from PIL import Image


def compress_pdf(input_path: str, output_path: str, compression_percentage: int) -> tuple[bool, str]:
    """
    Compress a PDF file by rendering pages as images and rebuilding the PDF.
    
    Args:
        input_path: Path to input PDF
        output_path: Path to save compressed PDF
        compression_percentage: Target quality percentage (e.g., 50 means 50% quality)
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        original_size = os.path.getsize(input_path)
        
        # Method 1: Use pdf2image to convert pages and rebuild with compression
        try:
            # Calculate DPI based on compression percentage
            # 100% = 300 DPI, 50% = 150 DPI, 10% = 72 DPI
            dpi = max(72, int((compression_percentage / 100.0) * 300))
            jpeg_quality = max(10, int(compression_percentage * 0.7))
            
            # Convert PDF pages to images
            images = convert_from_path(input_path, dpi=dpi, fmt='ppm')
            
            if not images:
                raise Exception("Failed to convert PDF to images")
            
            # Create new PDF from compressed images
            image_list = []
            for img in images:
                # Reduce image mode to RGB for better compression
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Compress image
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='JPEG', quality=jpeg_quality, optimize=True)
                img_byte_arr.seek(0)
                image_list.append(Image.open(img_byte_arr).convert('RGB'))
            
            # Save as PDF
            if image_list:
                image_list[0].save(
                    output_path,
                    save_all=True,
                    append_images=image_list[1:],
                    duration=0,
                    loop=0,
                    quality=jpeg_quality,
                    optimize=True
                )
            
            compressed_size = os.path.getsize(output_path)
            compression_ratio = (compressed_size / original_size) * 100
            
            message = (f"Successfully compressed PDF!\n"
                      f"Original size: {original_size / (1024*1024):.2f} MB\n"
                      f"Compressed size: {compressed_size / (1024*1024):.2f} MB\n"
                      f"Compression ratio: {compression_ratio:.1f}%\n"
                      f"Pages: {len(images)}\n"
                      f"DPI: {dpi}, Quality: {jpeg_quality}%")
            
            return True, message
            
        except Exception as e:
            # Fallback: Try Ghostscript
            try:
                dpi = max(72, int((compression_percentage / 100.0) * 300))
                
                gs_cmd = [
                    'gs',
                    '-q',
                    '-dNOPAUSE',
                    '-dBATCH',
                    '-dSAFER',
                    '-sDEVICE=pdfwrite',
                    '-dCompatibilityLevel=1.4',
                    '-dPDFSETTINGS=/ebook',
                    f'-r{dpi}x{dpi}',
                    '-dDetectDuplicateImages',
                    '-dCompressFonts=true',
                    f'-sOutputFile={output_path}',
                    '--',
                    input_path
                ]
                
                result = subprocess.run(gs_cmd, capture_output=True, timeout=300, text=True)
                
                if result.returncode == 0 and os.path.exists(output_path):
                    compressed_size = os.path.getsize(output_path)
                    if compressed_size > 1000:
                        compression_ratio = (compressed_size / original_size) * 100
                        
                        message = (f"Successfully compressed PDF with Ghostscript!\n"
                                  f"Original size: {original_size / (1024*1024):.2f} MB\n"
                                  f"Compressed size: {compressed_size / (1024*1024):.2f} MB\n"
                                  f"Compression ratio: {compression_ratio:.1f}%\n"
                                  f"DPI: {dpi}")
                        return True, message
            except:
                pass
            
            # Fallback: Use pypdf with image extraction
            try:
                with open(input_path, 'rb') as f:
                    reader = PdfReader(f)
                    writer = PdfWriter()
                    
                    jpeg_quality = max(5, int(compression_percentage * 0.6))
                    images_compressed = 0
                    
                    for page_num in range(len(reader.pages)):
                        page = reader.pages[page_num]
                        
                        if "/Resources" in page and "/XObject" in page["/Resources"]:
                            try:
                                xObject = page["/Resources"]["/XObject"].get_object()
                                
                                for obj_name in list(xObject.keys()):
                                    try:
                                        obj = xObject[obj_name].get_object()
                                        
                                        if "/Subtype" in obj and obj["/Subtype"] == "/Image":
                                            width = obj.get("/Width")
                                            height = obj.get("/Height")
                                            
                                            if not width or not height:
                                                continue
                                            
                                            try:
                                                img_data = obj.get_data()
                                            except:
                                                continue
                                            
                                            try:
                                                img = Image.frombytes('RGB', (width, height), img_data)
                                            except:
                                                try:
                                                    img = Image.frombytes('L', (width, height), img_data)
                                                    img = img.convert('RGB')
                                                except:
                                                    continue
                                            
                                            scale_factor = compression_percentage / 100.0
                                            new_width = max(100, int(width * scale_factor))
                                            new_height = max(100, int(height * scale_factor))
                                            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                                            
                                            img_bytes = io.BytesIO()
                                            img.save(img_bytes, format='JPEG', 
                                                    quality=jpeg_quality, optimize=True)
                                            img_bytes.seek(0)
                                            
                                            obj._data = img_bytes.getvalue()
                                            images_compressed += 1
                                    except:
                                        continue
                            except:
                                pass
                        
                        writer.add_page(page)
                    
                    with open(output_path, 'wb') as output_file:
                        writer.write(output_file)
                    
                    compressed_size = os.path.getsize(output_path)
                    compression_ratio = (compressed_size / original_size) * 100
                    
                    message = (f"Successfully compressed PDF!\n"
                              f"Original size: {original_size / (1024*1024):.2f} MB\n"
                              f"Compressed size: {compressed_size / (1024*1024):.2f} MB\n"
                              f"Compression ratio: {compression_ratio:.1f}%\n"
                              f"Images processed: {images_compressed}\n"
                              f"Quality: {jpeg_quality}%")
                    
                    return True, message
            except:
                pass
            
            raise Exception(str(e))
            
    except Exception as e:
        return False, f"Error compressing PDF: {str(e)}"
