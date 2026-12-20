import io

import qrcode
from qrcode.constants import ERROR_CORRECT_M


def make_qr_png(student_id):
    """Return PNG bytes of a QR code that contains only the student ID."""
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=12, border=4)
    qr.add_data(student_id)
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    return buf.getvalue()
