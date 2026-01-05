import io
from pathlib import Path

from flask import Flask, render_template_string, request, send_file

from DocumentScanner import run_scan

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Mini Scanner</title>
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css"
      rel="stylesheet"
    />
    <style>
      * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }
      
      body {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #4facfe 75%, #00f2fe 100%);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        min-height: 100vh;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        position: relative;
      }
      
      @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
      }
      
      body::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        z-index: -1;
      }
      
      .container {
        position: relative;
        z-index: 1;
      }
      
      .hero {
        text-align: center;
        margin-bottom: 40px;
        padding: 30px 0;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(10px);
        animation: fadeInDown 0.8s ease;
      }
      
      @keyframes fadeInDown {
        from {
          opacity: 0;
          transform: translateY(-30px);
        }
        to {
          opacity: 1;
          transform: translateY(0);
        }
      }
      
      .hero h1 {
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        margin-bottom: 10px;
        letter-spacing: -1px;
      }
      
      .hero p {
        color: #6c757d;
        font-size: 1.1rem;
        font-weight: 400;
      }
      
      .card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.3);
        transition: all 0.3s ease;
        animation: fadeInUp 0.8s ease;
      }
      
      @keyframes fadeInUp {
        from {
          opacity: 0;
          transform: translateY(30px);
        }
        to {
          opacity: 1;
          transform: translateY(0);
        }
      }
      
      .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 25px 70px rgba(0, 0, 0, 0.2);
      }
      
      .card h5 {
        color: #667eea;
        font-weight: 700;
        font-size: 1.4rem;
        margin-bottom: 20px;
        padding-bottom: 15px;
        border-bottom: 2px solid #f0f0f0;
      }
      
      .form-label {
        font-weight: 600;
        color: #495057;
        margin-bottom: 8px;
        font-size: 0.95rem;
      }
      
      .form-control {
        border-radius: 10px;
        border: 2px solid #e9ecef;
        padding: 10px 15px;
        transition: all 0.3s ease;
        font-size: 0.95rem;
      }
      
      .form-control:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.15);
        transform: translateY(-2px);
      }
      
      .form-check-label {
        color: #495057;
        font-weight: 500;
      }
      
      .form-check-input:checked {
        background-color: #667eea;
        border-color: #667eea;
      }
      
      .btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        border-radius: 12px;
        padding: 12px 30px;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }
      
      .btn-primary:hover {
        transform: translateY(-3px);
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
      }
      
      .btn-primary:active {
        transform: translateY(-1px);
      }
      
      .btn-outline-success {
        border-radius: 10px;
        padding: 8px 20px;
        font-weight: 600;
        border-width: 2px;
        transition: all 0.3s ease;
      }
      
      .btn-outline-success:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(40, 167, 69, 0.3);
      }
      
      .alert {
        border-radius: 12px;
        border: none;
        font-weight: 500;
      }
      
      .alert-danger {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
      }
      
      .accordion-item {
        background: rgba(255, 255, 255, 0.95);
        border: none;
        border-radius: 15px !important;
        margin-bottom: 15px;
        overflow: hidden;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
      }
      
      .accordion-item:hover {
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
      }
      
      .accordion-button {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border: none;
        font-weight: 600;
        color: #495057;
        padding: 18px 25px;
        border-radius: 15px !important;
        transition: all 0.3s ease;
      }
      
      .accordion-button:not(.collapsed) {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
      }
      
      .accordion-button:not(.collapsed) .text-muted {
        color: rgba(255, 255, 255, 0.9) !important;
      }
      
      .accordion-button:not(.collapsed) small {
        color: rgba(255, 255, 255, 0.9) !important;
      }
      
      .accordion-button:focus {
        box-shadow: 0 0 0 0.25rem rgba(102, 126, 234, 0.25);
      }
      
      .accordion-button::after {
        background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='%23495057'%3e%3cpath fill-rule='evenodd' d='M1.646 4.646a.5.5 0 0 1 .708 0L8 10.293l5.646-5.647a.5.5 0 0 1 .708.708l-6 6a.5.5 0 0 1-.708 0l-6-6a.5.5 0 0 1 0-.708z'/%3e%3c/svg%3e");
        transition: transform 0.3s ease;
      }
      
      .accordion-button:not(.collapsed)::after {
        background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='%23ffffff'%3e%3cpath fill-rule='evenodd' d='M1.646 4.646a.5.5 0 0 1 .708 0L8 10.293l5.646-5.647a.5.5 0 0 1 .708.708l-6 6a.5.5 0 0 1-.708 0l-6-6a.5.5 0 0 1 0-.708z'/%3e%3c/svg%3e");
        transform: rotate(180deg);
      }
      
      .accordion-body {
        background: rgba(255, 255, 255, 0.98);
        padding: 35px 40px;
      }
      
      .accordion-body h6 {
        color: #667eea;
        font-weight: 700;
        font-size: 1.2rem;
        margin-bottom: 25px;
        padding-bottom: 15px;
        border-bottom: 2px solid #f0f0f0;
      }
      
      .accordion-body .row {
        margin-left: -8px;
        margin-right: -8px;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
      }
      
      .accordion-body .row > [class*="col-"] {
        padding-left: 8px;
        padding-right: 8px;
        margin-bottom: 20px;
        display: flex;
        flex-direction: column;
        flex: 1;
        min-width: 0;
      }
      
      .accordion-body .row > [class*="col-"] > img {
        width: 100%;
        height: auto;
        object-fit: contain;
      }
      
      .accordion-body .mb-3 {
        margin-bottom: 0 !important;
      }
      
      .img-fluid {
        transition: all 0.3s ease;
        border-radius: 12px;
      }
      
      .img-fluid:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
      }
      
      .fw-semibold {
        color: #495057;
        font-weight: 600;
        margin-bottom: 12px !important;
        display: block;
      }
      
      .fw-semibold.small {
        font-size: 0.8rem;
        line-height: 1.3;
        word-break: break-word;
      }
      
      .accordion-body img {
        width: 100%;
        height: auto;
        display: block;
      }
      
      footer {
        color: rgba(255, 255, 255, 0.9);
        font-size: 14px;
        margin-top: 50px;
        padding: 20px;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        font-weight: 500;
      }
      
      .text-muted {
        color: #6c757d !important;
        font-style: italic;
      }
      
      .modal-content {
        border-radius: 15px;
        border: none;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
      }
      
      .modal-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 15px 15px 0 0;
        border: none;
      }
      
      .modal-title {
        font-weight: 700;
      }
      
      .btn-close {
        filter: invert(1);
      }
      
      .modal-body {
        padding: 20px;
        background: #f8f9fa;
      }
      
      .modal-body img {
        max-height: 80vh;
        width: auto;
        border-radius: 10px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
      }
      
      .border {
        border: 2px solid #e9ecef !important;
      }
      
      .border.rounded {
        border-radius: 12px !important;
      }
      
      @media (max-width: 768px) {
        .hero h1 {
          font-size: 2rem;
        }
        
        .card {
          margin-bottom: 20px;
        }
      }
    </style>
  </head>
  <body>
    <div class="container py-4">
      <div class="hero">
        <h1>Mini Scanner</h1>
        <p>Upload ảnh, tinh chỉnh threshold, xuất PNG/PDF cho từng trang.</p>
      </div>

      <div class="row g-4">
        <div class="col-lg-5">
          <div class="card p-4">
            <h5 class="mb-3">Cấu hình & Scan</h5>
            {% if error %}
              <div class="alert alert-danger py-2">{{ error }}</div>
            {% endif %}
            <form method="post" enctype="multipart/form-data" class="vstack gap-3">
              <div>
                <label class="form-label">Chọn ảnh</label>
                <input type="file" name="image" accept="image/*" class="form-control" required />
              </div>

              <div class="row g-2">
                <div class="col">
                  <label class="form-label">Block size (lẻ)</label>
                  <input type="number" name="block_size" value="{{block_size or 11}}" min="3" step="2" class="form-control" />
                </div>
                <div class="col">
                  <label class="form-label">Offset</label>
                  <input type="number" name="offset" value="{{offset or 10}}" class="form-control" />
                </div>
              </div>

              <div class="row g-2">
                <div class="col">
                  <label class="form-label">Max pages</label>
                  <input type="number" name="max_pages" value="{{max_pages or 5}}" min="1" class="form-control" />
                </div>
                <div class="col">
                  <label class="form-label">Min area ratio</label>
                  <input type="number" name="min_area" value="{{min_area or 0.02}}" step="0.01" min="0.01" max="1" class="form-control" />
                </div>
              </div>

              <div class="row g-2">
                <div class="col">
                  <label class="form-label">CLAHE clip</label>
                  <input type="number" name="clahe_clip" value="{{clahe_clip or 2.0}}" step="0.5" min="0.5" class="form-control" />
                </div>
                <div class="col">
                  <label class="form-label">Sharpen alpha</label>
                  <input type="number" name="sharpen_alpha" value="{{sharpen_alpha or 1.5}}" step="0.1" min="1.0" class="form-control" />
                </div>
              </div>

              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="enable_enhance" id="enable_enhance" {% if enable_enhance %}checked{% endif %}>
                <label class="form-check-label" for="enable_enhance">
                  Tăng tương phản/nét trước khi threshold
                </label>
              </div>

              <button class="btn btn-primary w-100" type="submit">Scan</button>
            </form>
          </div>
        </div>

        <div class="col-lg-7">
          <div class="card p-4 h-100">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h5 class="mb-0">Kết quả</h5>
              {% if pdf_name %}
                <a class="btn btn-outline-success btn-sm" href="/file/{{pdf_name}}">Tải PDF</a>
              {% endif %}
            </div>
            {% if pages %}
              <div class="accordion" id="resultAccordion">
                {% for p in pages %}
                  <div class="accordion-item">
                    <h2 class="accordion-header" id="heading{{loop.index}}">
                      <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#collapse{{loop.index}}">
                        <span class="me-2">Trang {{loop.index}} - {{p.name}}</span>
                        <small class="text-muted ms-auto">(Click để xem chi tiết các bước xử lý)</small>
                      </button>
                    </h2>
                    <div id="collapse{{loop.index}}" class="accordion-collapse collapse" data-bs-parent="#resultAccordion">
                      <div class="accordion-body">
                        <div class="mb-3">
                          <h6 class="fw-semibold mb-3">Các bước xử lý cho Trang {{loop.index}}</h6>
                        <div class="row g-3 d-flex justify-content-between">
                            <div class="col-6 col-md-4 col-lg" style="flex: 1; min-width: 0;">
                              <div class="fw-semibold small mb-1">1. Resize</div>
                              <img src="/file/{{global_debug.resized}}" class="img-fluid border rounded image-clickable" alt="Resize" data-bs-toggle="modal" data-bs-target="#imageModal{{loop.index}}_1" />
                            </div>
                            <div class="col-6 col-md-4 col-lg" style="flex: 1; min-width: 0;">
                              <div class="fw-semibold small mb-1">2. Edges</div>
                              <img src="/file/{{global_debug.edged}}" class="img-fluid border rounded image-clickable" alt="Edges" data-bs-toggle="modal" data-bs-target="#imageModal{{loop.index}}_2" />
                            </div>
                            <div class="col-6 col-md-4 col-lg" style="flex: 1; min-width: 0;">
                              <div class="fw-semibold small mb-1">3. Corner Points</div>
                              <img src="/file/{{global_debug.overlay}}" class="img-fluid border rounded image-clickable" alt="Corner Points" data-bs-toggle="modal" data-bs-target="#imageModal{{loop.index}}_3" />
                            </div>
                            <div class="col-6 col-md-4 col-lg" style="flex: 1; min-width: 0;">
                              <div class="fw-semibold small mb-1">4. Warped</div>
                              <img src="/file/{{debug_pages[loop.index0]['warped']}}" class="img-fluid border rounded image-clickable" alt="Warped" data-bs-toggle="modal" data-bs-target="#imageModal{{loop.index}}_4" />
                          </div>
                            <div class="col-6 col-md-4 col-lg" style="flex: 1; min-width: 0;">
                              <div class="fw-semibold small mb-1">5. Scanned</div>
                              <img src="/file/{{p.name}}" class="img-fluid border rounded image-clickable" alt="Scanned" data-bs-toggle="modal" data-bs-target="#imageModal{{loop.index}}_5" />
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <!-- Modals for image viewing -->
                    <div class="modal fade" id="imageModal{{loop.index}}_1" tabindex="-1" aria-labelledby="imageModalLabel{{loop.index}}_1" aria-hidden="true">
                      <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" id="imageModalLabel{{loop.index}}_1">1. Resize - Trang {{loop.index}}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                          </div>
                          <div class="modal-body text-center">
                            <img src="/file/{{global_debug.resized}}" class="img-fluid" alt="Resize" />
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div class="modal fade" id="imageModal{{loop.index}}_2" tabindex="-1" aria-labelledby="imageModalLabel{{loop.index}}_2" aria-hidden="true">
                      <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" id="imageModalLabel{{loop.index}}_2">2. Edges - Trang {{loop.index}}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                          </div>
                          <div class="modal-body text-center">
                            <img src="/file/{{global_debug.edged}}" class="img-fluid" alt="Edges" />
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div class="modal fade" id="imageModal{{loop.index}}_3" tabindex="-1" aria-labelledby="imageModalLabel{{loop.index}}_3" aria-hidden="true">
                      <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" id="imageModalLabel{{loop.index}}_3">3. Corner Points - Trang {{loop.index}}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                          </div>
                          <div class="modal-body text-center">
                            <img src="/file/{{global_debug.overlay}}" class="img-fluid" alt="Corner Points" />
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div class="modal fade" id="imageModal{{loop.index}}_4" tabindex="-1" aria-labelledby="imageModalLabel{{loop.index}}_4" aria-hidden="true">
                      <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" id="imageModalLabel{{loop.index}}_4">4. Warped - Trang {{loop.index}}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                          </div>
                          <div class="modal-body text-center">
                            <img src="/file/{{debug_pages[loop.index0]['warped']}}" class="img-fluid" alt="Warped" />
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div class="modal fade" id="imageModal{{loop.index}}_5" tabindex="-1" aria-labelledby="imageModalLabel{{loop.index}}_5" aria-hidden="true">
                      <div class="modal-dialog modal-lg modal-dialog-centered">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" id="imageModalLabel{{loop.index}}_5">5. Scanned - Trang {{loop.index}}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                          </div>
                          <div class="modal-body text-center">
                            <img src="/file/{{p.name}}" class="img-fluid" alt="Scanned" />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                {% endfor %}
              </div>
            {% else %}
              <div class="text-muted">Chưa có kết quả. Hãy upload ảnh và bấm Scan.</div>
            {% endif %}
          </div>
        </div>
      </div>

      <footer class="text-center">Mini scanner demo – OpenCV + Flask</footer>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
  </body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    pages = []
    debug_pages = []
    pdf_name = None
    global_debug = {}
    error = None

    # giữ lại giá trị form để hiển thị lại
    form_defaults = {
        "block_size": 11,
        "offset": 10,
        "max_pages": 5,
        "min_area": 0.02,
        "clahe_clip": 2.0,
        "sharpen_alpha": 1.5,
        "enable_enhance": True,
    }

    if request.method == "POST":
        file = request.files.get("image")
        if not file:
            error = "Thiếu file ảnh."
        else:
            block_size = int(request.form.get("block_size", 11))
            if block_size % 2 == 0:
                block_size += 1  # block size cần lẻ
            offset = int(request.form.get("offset", 10))
            max_pages = int(request.form.get("max_pages", 5))
            min_area = float(request.form.get("min_area", 0.02))

            clahe_clip = float(request.form.get("clahe_clip", 2.0))
            sharpen_alpha = float(request.form.get("sharpen_alpha", 1.5))
            enable_enhance = request.form.get("enable_enhance") is not None

            form_defaults.update(
                block_size=block_size,
                offset=offset,
                max_pages=max_pages,
                min_area=min_area,
                clahe_clip=clahe_clip,
                sharpen_alpha=sharpen_alpha,
                enable_enhance=enable_enhance,
            )

            uploads = Path("uploads")
            uploads.mkdir(exist_ok=True)
            img_path = uploads / file.filename
            file.save(img_path)

            try:
                pages, pdf_path, debug_paths = run_scan(
                    img_path=str(img_path),
                    max_pages=max_pages,
                    min_area_ratio=min_area,
                    block_size=block_size,
                    offset=offset,
                    enhance=enable_enhance,
                    clahe_clip=clahe_clip,
                    sharpen_alpha=sharpen_alpha,
                    out_dir="output",
                    save_pdf=True,
                    return_debug=True,
                )
                pages = [Path(p) for p in pages]
                debug_pages = [
                    {"warped": Path(d["warped"]), "gray": Path(d["gray"]), "enhanced": Path(d["enhanced"]), "scanned": Path(d["scanned"])}
                    for d in debug_paths["pages"]
                ]
                if debug_paths.get("global"):
                    global_debug = {k: Path(v) for k, v in debug_paths["global"].items()}
                pdf_name = pdf_path.name if pdf_path else None
                
                # Tính toán đường dẫn tương đối từ output để hiển thị trong template
                output_path = Path("output")
                for dbg_page in debug_pages:
                    for key in ["warped", "gray", "enhanced", "scanned"]:
                        if dbg_page[key].exists():
                            rel_path = dbg_page[key].relative_to(output_path)
                            dbg_page[key] = str(rel_path).replace("\\", "/")
                if global_debug:
                    for key in global_debug:
                        if global_debug[key].exists():
                            rel_path = global_debug[key].relative_to(output_path)
                            global_debug[key] = str(rel_path).replace("\\", "/")
            except Exception as exc:  # hiển thị lỗi ra UI
                error = f"Lỗi xử lý: {exc}"

    return render_template_string(
        HTML,
        pages=pages,
        pdf_name=pdf_name,
        debug_pages=debug_pages,
        global_debug=global_debug,
        error=error,
        **form_defaults,
    )


@app.route("/file/<path:filename>")
def serve_file(filename):
    # Hỗ trợ cả file trong output/ và output/debug/
    path = Path("output") / filename
    if not path.exists():
        return "Not found", 404
    return send_file(path)


if __name__ == "__main__":
    app.run(debug=True, port=5000)

