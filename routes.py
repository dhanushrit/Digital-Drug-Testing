import hashlib, io, os, uuid
import cv2
import numpy as np
from flask import render_template, request, redirect, url_for, flash, abort, send_file
from flask_login import login_required, current_user
from reportlab.pdfgen import canvas
from models import db, Kit, Colour, Case, Result, Audit

UPLOADS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

def log(action):
    db.session.add(Audit(user_id=current_user.id, action=action))

def get_case(case_id):
    case = db.get_or_404(Case, case_id)
    if current_user.role == "officer" and case.user_id != current_user.id:
        abort(403)
    return case

def patch(img, x, y):
    h, w = img.shape[:2]
    px, py = int(x * (w - 1)), int(y * (h - 1))
    area = img[max(py - 7, 0):py + 8, max(px - 7, 0):px + 8]
    return np.median(area.reshape(-1, 3), axis=0)

def lab(bgr):
    pixel = np.float32([[bgr]]) / 255
    return cv2.cvtColor(pixel, cv2.COLOR_BGR2LAB)[0, 0]

def classify(img, sample, white, refs):
    white_bgr = patch(img, *white)
    if white_bgr.min() < 80:
        raise ValueError("White card point is too dark. Retake the photo or tap the card again.")
    bgr = np.clip(patch(img, *sample) * 235 / white_bgr, 0, 255)
    result = "Inconclusive"
    if refs:
        dist, ref = min(((np.linalg.norm(lab(bgr) - lab([c.b, c.g, c.r])), c) for c in refs), key=lambda t: t[0])
        if dist < 25:  # tune this with real test photos
            result = ref.result
    return result, ",".join(str(int(v)) for v in bgr[::-1])

def register_routes(app):
    @app.route("/")
    @login_required
    def dashboard():
        query = Case.query
        if current_user.role == "officer":
            query = query.filter_by(user_id=current_user.id)
        return render_template("dashboard.html", cases=query.order_by(Case.id.desc()).all())

    @app.route("/cases", methods=["POST"])
    @login_required
    def new_case():
        number = request.form["case_no"].strip()
        desc = request.form["sample_desc"].strip()
        if not number or not desc or Case.query.filter_by(case_no=number).first():
            flash("Enter a new case number and a sample description.")
            return redirect(url_for("dashboard"))
        case = Case(case_no=number, sample_desc=desc, user_id=current_user.id)
        db.session.add(case)
        log(f"Created case {number}")
        db.session.commit()
        return redirect(url_for("case_page", case_id=case.id))

    @app.route("/cases/<int:case_id>", methods=["GET", "POST"])
    @login_required
    def case_page(case_id):
        case = get_case(case_id)
        if request.method == "POST":
            try:
                kit = db.session.get(Kit, int(request.form["kit_id"]))
                sample = float(request.form["sx"]), float(request.form["sy"])
                white = float(request.form["wx"]), float(request.form["wy"])
                if not kit or not all(0 <= v <= 1 for v in sample + white):
                    raise ValueError("Choose a kit and tap both points.")
                data = request.files["photo"].read()
                img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
                if img is None:
                    raise ValueError("Upload a JPG or PNG photo.")
                result, rgb = classify(img, sample, white, Colour.query.filter_by(kit_id=kit.id).all())
            except ValueError as error:
                flash(str(error))
            else:
                os.makedirs(UPLOADS, exist_ok=True)
                name = uuid.uuid4().hex + ".img"
                with open(os.path.join(UPLOADS, name), "wb") as f:
                    f.write(data)
                db.session.add(Result(case_id=case.id, kit_id=kit.id, result=result, rgb=rgb,
                    latitude=request.form.get("lat", type=float), longitude=request.form.get("lon", type=float),
                    photo=name, photo_hash=hashlib.sha256(data).hexdigest()))
                log(f"Test on case {case.case_no}: {result}")
                db.session.commit()
            return redirect(url_for("case_page", case_id=case.id))
        return render_template("case.html", case=case, kits=Kit.query.all())

    @app.route("/cases/<int:case_id>/report")
    @login_required
    def report(case_id):
        case = get_case(case_id)
        out = io.BytesIO()
        pdf = canvas.Canvas(out)
        y = 800

        def line(text):
            nonlocal y
            if y < 50:
                pdf.showPage()
                y = 800
            pdf.drawString(40, y, text[:100])
            y -= 18

        line("Field Drug Test Report (presumptive - lab confirmation required)")
        line(f"Case: {case.case_no}   Officer: {case.officer.name}")
        line(f"Sample: {case.sample_desc}")
        for r in case.results:
            try:
                with open(os.path.join(UPLOADS, r.photo), "rb") as f:
                    intact = hashlib.sha256(f.read()).hexdigest() == r.photo_hash
            except OSError:
                intact = False
            line("")
            line(f"{r.created_at}  {r.kit.name}: {r.result}  (RGB {r.rgb})")
            line(f"Location: {r.latitude}, {r.longitude}")
            line(f"Photo check: {'matches stored hash' if intact else 'MISSING OR CHANGED'}")
            line(f"SHA-256: {r.photo_hash}")
        pdf.save()
        out.seek(0)
        log(f"Downloaded report for case {case.case_no}")
        db.session.commit()
        return send_file(out, mimetype="application/pdf", as_attachment=True, download_name="report.pdf")

    @app.route("/audit")
    @login_required
    def audit():
        if current_user.role != "admin":
            abort(403)
        return render_template("audit.html", logs=Audit.query.order_by(Audit.id.desc()).limit(200).all())
