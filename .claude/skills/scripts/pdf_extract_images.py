import os
import pymupdf


def extract_question_images(pdf_name: str, page_num: int, xrefs: list[int], output_dir: str = "static/images") -> dict:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(script_dir, '../../../pdf', f'{pdf_name}.pdf')
    doc = pymupdf.open(pdf_path)

    year = pdf_name[:4]
    save_dir = os.path.join(output_dir, year)
    os.makedirs(save_dir, exist_ok=True)

    result = []
    for i, xref in enumerate(xrefs):
        img_data = doc.extract_image(xref)
        if i == 0:
            filename = f'page{page_num}_body.png'
        else:
            filename = f'page{page_num}_option{i}.png'
        save_path = os.path.join(save_dir, filename)
        with open(save_path, 'wb') as f:
            f.write(img_data['image'])
        result.append({
            'xref': xref,
            'image_src': f'/static/images/{year}/{filename}',
            'width': img_data['width'],
            'height': img_data['height'],
        })
        print(f'저장: {save_path} ({img_data["width"]}x{img_data["height"]})')

    return result


if __name__ == "__main__":
    result = extract_question_images(
        pdf_name='2023년2급류스포츠지도사A형문제지KSPO',
        page_num=16,
        xrefs=[371, 372, 373, 374, 375]
    )
    for r in result:
        print(r)
