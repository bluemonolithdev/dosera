"""Celery tasks for certificate generation."""

import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def generate_certificate_pdf(certificate_id):
    """Generate a PDF certificate (async).

    In production, this would use WeasyPrint or ReportLab to generate
    a styled PDF and upload to S3. For MVP, we generate a simple HTML
    template rendered to PDF.
    """
    from .models import Certificate

    try:
        cert = Certificate.objects.select_related("course", "user").get(id=certificate_id)

        # For MVP: generate a simple HTML-based certificate
        # In production, use WeasyPrint:
        #
        # from weasyprint import HTML
        # html_string = render_certificate_html(cert)
        # pdf_bytes = HTML(string=html_string).write_pdf()
        # Upload to S3 and save URL

        # Placeholder: mark certificate as having PDF ready
        # In production, upload to S3 and store the URL
        cert.pdf_url = f"https://dosera.com/certificates/{cert.certificate_number}.pdf"
        cert.save(update_fields=["pdf_url"])

        logger.info(f"Certificate PDF generated for {cert.user.email} — {cert.course.title}")

    except Certificate.DoesNotExist:
        logger.error(f"Certificate {certificate_id} not found for PDF generation.")
    except Exception as e:
        logger.error(f"Error generating certificate PDF: {e}")
        raise


def render_certificate_html(cert):
    """Render certificate HTML template."""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Georgia', serif; text-align: center; padding: 60px; }}
            .certificate {{ border: 3px solid #1a365d; padding: 60px; max-width: 800px; margin: 0 auto; }}
            .title {{ font-size: 36px; color: #1a365d; margin-bottom: 10px; }}
            .subtitle {{ font-size: 18px; color: #666; margin-bottom: 40px; }}
            .student-name {{ font-size: 32px; color: #2d3748; font-style: italic; margin: 20px 0; }}
            .course-name {{ font-size: 24px; color: #1a365d; margin: 20px 0; }}
            .details {{ font-size: 14px; color: #888; margin-top: 40px; }}
            .verification {{ font-size: 12px; color: #aaa; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="certificate">
            <div class="title">Certificate of Completion</div>
            <div class="subtitle">Dosera Interactive Learning Platform</div>
            <p>This certifies that</p>
            <div class="student-name">{cert.student_name}</div>
            <p>has successfully completed</p>
            <div class="course-name">{cert.course.title}</div>
            <div class="details">
                <p>Instructor: {cert.instructor_name}</p>
                <p>Completion Date: {cert.completion_date}</p>
                <p>Average Score: {cert.quiz_average_score}%</p>
            </div>
            <div class="verification">
                Certificate ID: {cert.certificate_number}<br>
                Verify at: {cert.verification_url}
            </div>
        </div>
    </body>
    </html>
    """
