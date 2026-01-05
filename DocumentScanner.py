import argparse
import os
from pathlib import Path
from typing import List, Tuple

import cv2
import imutils
import numpy as np
from imutils.perspective import four_point_transform
from skimage.filters import threshold_local
from PIL import Image


def find_quadrilateral_contours(
    image: np.ndarray,
    max_pages: int = 10,
    min_area_ratio: float = 0.02,
    return_debug: bool = False,
):
    """Tìm các contour tứ giác lớn nhất (ưu tiên theo diện tích)."""
    resized_height = 800
    ratio = image.shape[0] / float(resized_height)
    resized = imutils.resize(image, height=resized_height)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edged = cv2.Canny(blurred, 75, 200)

    contours, _ = cv2.findContours(edged.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    quads = []
    img_area = resized.shape[0] * resized.shape[1]
    for idx, c in enumerate(contours):
        if len(quads) >= max_pages:
            break
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        area_ratio = cv2.contourArea(approx) / img_area
        if len(approx) == 4 and area_ratio >= min_area_ratio:
            quads.append(approx.reshape(4, 2) * ratio)  # chuyển về toạ độ ảnh gốc
    debug = {}
    if return_debug:
        overlay = resized.copy()
        for i, q in enumerate(quads, start=1):
            pts = (q / ratio).astype(int)
            # Vẽ đường viền tứ giác
            cv2.polylines(overlay, [pts], isClosed=True, color=(0, 255, 0), thickness=3)
            # Vẽ các điểm góc với circle
            for pt in pts:
                # Vẽ circle tại mỗi góc
                cv2.circle(overlay, tuple(pt), 8, (0, 0, 255), -1)  # Điểm đỏ đầy
                cv2.circle(overlay, tuple(pt), 10, (255, 255, 255), 2)  # Viền trắng
            
            # Vẽ nhãn số thứ tự trang ở góc trên trái của tứ giác
            text = f"Trang {i}"
            text_pos = (pts[0][0] - 15, pts[0][1] - 10)
            # Tính kích thước text để vẽ background
            (text_width, text_height), baseline = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2
            )
            # Vẽ background đen cho text
            cv2.rectangle(
                overlay,
                (text_pos[0] - 5, text_pos[1] - text_height - 5),
                (text_pos[0] + text_width + 5, text_pos[1] + baseline + 5),
                (0, 0, 0),
                -1,
            )
            # Vẽ text màu xanh lá
            cv2.putText(
                overlay,
                text,
                text_pos,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )
        debug = {"resized": resized, "edged": edged, "overlay": overlay}
    return quads, debug


def scan_page(
    image: np.ndarray,
    quad: np.ndarray,
    block_size: int = 11,
    offset: int = 10,
    enhance: bool = True,
    clahe_clip: float = 2.0,
    sharpen_alpha: float = 1.5,
):
    """Biến tứ giác về ảnh phẳng + threshold để trông như scan."""
    warped = four_point_transform(image, quad)
    warped_gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    enhanced = warped_gray

    # Tăng tương phản và nét trước khi threshold
    if enhance:
        clahe = cv2.createCLAHE(clipLimit=clahe_clip, tileGridSize=(8, 8))
        enhanced = clahe.apply(enhanced)
        blurred = cv2.GaussianBlur(enhanced, (0, 0), sigmaX=1.2)
        enhanced = cv2.addWeighted(enhanced, sharpen_alpha, blurred, -(sharpen_alpha - 1), 0)

    T = threshold_local(enhanced, block_size, offset=offset, method="gaussian")
    scanned = (enhanced > T).astype("uint8") * 255
    return warped, warped_gray, enhanced, scanned


def save_pages(pages: List[np.ndarray], out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for idx, page in enumerate(pages, start=1):
        out_path = out_dir / f"scan_{idx:02d}.png"
        cv2.imwrite(str(out_path), page)
        paths.append(out_path)
    return paths


def export_pdf(image_paths: List[Path], out_path: Path):
    pil_imgs = [Image.open(p).convert("RGB") for p in image_paths]
    if not pil_imgs:
        return None
    out_path.parent.mkdir(parents=True, exist_ok=True)
    first, *rest = pil_imgs
    first.save(out_path, save_all=True, append_images=rest)
    return out_path


def save_debug_pages(debug_pages: List[dict], out_dir: Path):
    """Lưu các bước trung gian cho từng trang."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for idx, dbg in enumerate(debug_pages, start=1):
        entry = {}
        warped_path = out_dir / f"scan_{idx:02d}_warped.png"
        gray_path = out_dir / f"scan_{idx:02d}_gray.png"
        enhanced_path = out_dir / f"scan_{idx:02d}_enhanced.png"
        scanned_path = out_dir / f"scan_{idx:02d}.png"  # trùng với file final để tham chiếu
        cv2.imwrite(str(warped_path), dbg["warped"])
        cv2.imwrite(str(gray_path), dbg["gray"])
        cv2.imwrite(str(enhanced_path), dbg["enhanced"])
        # scanned đã được lưu trong save_pages, nhưng lưu lại phòng khi gọi riêng
        cv2.imwrite(str(scanned_path), dbg["scanned"])
        entry["warped"] = warped_path
        entry["gray"] = gray_path
        entry["enhanced"] = enhanced_path
        entry["scanned"] = scanned_path
        out.append(entry)
    return out


def save_global_debug(debug: dict, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, img in debug.items():
        path = out_dir / f"{name}.png"
        cv2.imwrite(str(path), img)
        paths[name] = path
    return paths


def run_scan(
    img_path: str,
    max_pages: int = 10,
    min_area_ratio: float = 0.02,
    block_size: int = 11,
    offset: int = 10,
    enhance: bool = True,
    clahe_clip: float = 2.0,
    sharpen_alpha: float = 1.5,
    out_dir: str = "output",
    save_pdf: bool = True,
    return_debug: bool = False,
):
    image = cv2.imread(img_path)
    if image is None:
        raise FileNotFoundError(f"Không đọc được ảnh: {img_path}")

    quads, global_debug = find_quadrilateral_contours(
        image,
        max_pages=max_pages,
        min_area_ratio=min_area_ratio,
        return_debug=return_debug,
    )
    if not quads:
        raise RuntimeError("Không tìm thấy trang nào (contour tứ giác).")

    scanned_pages = []
    debug_pages = []
    for quad in quads:
        warped, gray, enhanced, scanned = scan_page(
            image,
            quad,
            block_size=block_size,
            offset=offset,
            enhance=enhance,
            clahe_clip=clahe_clip,
            sharpen_alpha=sharpen_alpha,
        )
        scanned_pages.append(scanned)
        debug_pages.append({"warped": warped, "gray": gray, "enhanced": enhanced, "scanned": scanned})

    out_dir_path = Path(out_dir)
    page_paths = save_pages(scanned_pages, out_dir_path)
    pdf_path = None
    if save_pdf:
        pdf_path = export_pdf(page_paths, out_dir_path / "scanned.pdf")
    debug_paths = {"pages": [], "global": {}}
    if return_debug:
        debug_dir = Path(out_dir) / "debug"
        debug_paths["pages"] = save_debug_pages(debug_pages, debug_dir)
        if global_debug:
            debug_paths["global"] = save_global_debug(global_debug, debug_dir)

    return page_paths, pdf_path, debug_paths


def main():
    parser = argparse.ArgumentParser(description="Mini document scanner (multi-page).")
    parser.add_argument("--image", default="b.jpg", help="Đường dẫn ảnh đầu vào.")
    parser.add_argument("--max-pages", type=int, default=5, help="Số trang tối đa cần tìm.")
    parser.add_argument("--min-area", type=float, default=0.02, help="Ngưỡng diện tích/tổng ảnh (0-1).")
    parser.add_argument("--block-size", type=int, default=11, help="Kích thước lân cận cho threshold.")
    parser.add_argument("--offset", type=int, default=10, help="Offset cho threshold.")
    parser.add_argument("--no-enhance", action="store_true", help="Tắt tăng tương phản/nét trước khi threshold.")
    parser.add_argument("--clahe-clip", type=float, default=2.0, help="Độ clip CLAHE (tương phản cục bộ).")
    parser.add_argument("--sharpen-alpha", type=float, default=1.5, help="Hệ số sharpen (unsharp mask).")
    parser.add_argument("--debug", action="store_true", help="Lưu thêm các bước trung gian (gray/enhanced).")
    parser.add_argument("--out-dir", default="output", help="Thư mục lưu kết quả.")
    parser.add_argument("--no-pdf", action="store_true", help="Không xuất PDF.")
    args = parser.parse_args()

    pages, pdf_path, debug_paths = run_scan(
        img_path=args.image,
        max_pages=args.max_pages,
        min_area_ratio=args.min_area,
        block_size=args.block_size,
        offset=args.offset,
        enhance=not args.no_enhance,
        clahe_clip=args.clahe_clip,
        sharpen_alpha=args.sharpen_alpha,
        out_dir=args.out_dir,
        save_pdf=not args.no_pdf,
        return_debug=args.debug,
    )

    print("Đã lưu trang scan:")
    for p in pages:
        print(f" - {p}")
    if pdf_path:
        print(f"Đã xuất PDF: {pdf_path}")
    if args.debug and debug_paths:
        print("Đã lưu bước trung gian:")
        for dbg in debug_paths["pages"]:
            print(f" - gray: {dbg['gray']}, enhanced: {dbg['enhanced']}")
        for k, v in debug_paths["global"].items():
            print(f" - {k}: {v}")


if __name__ == "__main__":
    main()