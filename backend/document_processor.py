import os
import json
from PIL import Image
from pdf2image import convert_from_path
from .ocr_service import ocr_service
from .config import settings

class DocumentProcessor:
    @staticmethod
    def pdf_to_images(pdf_path):
        """Convert PDF pages to PIL images."""
        return convert_from_path(pdf_path)

    @staticmethod
    def process(file_path):
        """
        Complete processing pipeline for Surya 0.17.1:
        1. Load File (PDF/Image)
        2. Run Surya OCR & Layout
        3. Reconstruct HTML
        4. Return structured data
        """
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            images = DocumentProcessor.pdf_to_images(file_path)
        else:
            images = [Image.open(file_path).convert("RGB")]

        # Run Surya Pipeline
        # ocr_results is List[OCRResult], layout_results is List[LayoutResult]
        ocr_results, layout_results = ocr_service.process_document(images)
        
        full_text = ""
        structured_data = []
        all_reconstructed_html = ""

        for page_idx, (ocr_res, layout_res) in enumerate(zip(ocr_results, layout_results)):
            page_data = {
                "page": page_idx + 1,
                "blocks": []
            }
            
            page_html = f"<div class='page' data-page='{page_idx + 1}'>"
            
            # Reconstruct based on layout
            # layout_res.bboxes is List[LayoutBox]
            for block in layout_res.bboxes:
                # Find text lines inside this layout block
                block_text = ""
                for line in ocr_res.text_lines:
                    # Check if line's bbox is inside layout block bbox
                    # ocr_res.text_lines.polygon -> convert to bbox
                    line_bbox = DocumentProcessor._poly_to_bbox(line.polygon)
                    if DocumentProcessor._is_inside(line_bbox, block.polygon[0] + block.polygon[2]): # Simplified poly to bbox check
                        block_text += line.text + " "
                
                block_text = block_text.strip()
                if not block_text: continue
                
                full_text += block_text + "\n"
                page_data["blocks"].append({
                    "text": block_text,
                    "bbox": block.polygon,
                    "label": block.label
                })
                
                # HTML Reconstruction based on Surya labels
                # Common labels: 'Text', 'Title', 'Heading', 'List', 'Table', 'Picture', 'Caption', 'Section-header', 'Footnote', 'Formula'
                label = block.label.lower()
                if 'title' in label:
                    page_html += f"<h1>{block_text}</h1>"
                elif 'heading' in label or 'section-header' in label:
                    page_html += f"<h2>{block_text}</h2>"
                elif 'list' in label:
                    page_html += f"<li>{block_text}</li>"
                elif 'table' in label:
                    page_html += f"<div class='ocr-table'>{block_text}</div>"
                else:
                    page_html += f"<p>{block_text}</p>"

            page_html += "</div>"
            all_reconstructed_html += page_html
            structured_data.append(page_data)

        return full_text, json.dumps(structured_data), all_reconstructed_html

    @staticmethod
    def _poly_to_bbox(poly):
        """Convert [x1,y1, x2,y2, x3,y3, x4,y4] or [[x,y], ...] to [xmin, ymin, xmax, ymax]."""
        if isinstance(poly[0], list):
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
        else:
            xs = poly[0::2]
            ys = poly[1::2]
        return [min(xs), min(ys), max(xs), max(ys)]

    @staticmethod
    def _is_inside(inner_bbox, outer_bbox_points):
        """Check if inner bbox is roughly inside outer bbox defined by [xmin, ymax, xmax, ymin] or similar."""
        # outer_bbox_points is usually from block.polygon which is [[x1,y1], [x2,y1], [x2,y2], [x1,y2]]
        # Let's just use a more robust check
        outer_bbox = DocumentProcessor._poly_to_bbox(outer_bbox_points)
        
        return (inner_bbox[0] >= outer_bbox[0] - 10 and
                inner_bbox[1] >= outer_bbox[1] - 10 and
                inner_bbox[2] <= outer_bbox[2] + 10 and
                inner_bbox[3] <= outer_bbox[3] + 10)

document_processor = DocumentProcessor()
