import os
import json
import pymupdf


def build_image_map(pdf_name: str) -> dict:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(script_dir, '../../../pdf', f'{pdf_name}.pdf')
    doc = pymupdf.open(pdf_path)

    image_map = {}
    for page_num, page in enumerate(doc, start=1):
        images = []
        for img in page.get_images(full=True):
            xref, w, h = img[0], img[2], img[3]
            if w > 300 and h > 300:
                rects = page.get_image_rects(xref)
                bbox = list(rects[0]) if rects else None
                images.append({
                    'xref': xref,
                    'width': w,
                    'height': h,
                    'bbox': bbox
                })
        if images:
            image_map[page_num] = images

    return image_map


if __name__ == "__main__":
    pdf_name = '2023년2급류스포츠지도사A형문제지KSPO'
    image_map = build_image_map(pdf_name)
    print(json.dumps(image_map, indent=2, ensure_ascii=False))
