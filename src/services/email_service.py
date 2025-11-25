import os
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import dotenv

from src.configs.config import IMAGE_DIR

dotenv.load_dotenv()
from datetime import datetime
from email.mime.application import MIMEApplication

from email.mime.image import MIMEImage

logger = logging.getLogger(__name__)

# Email configuration from environment variables
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '465'))
SENDER_EMAIL = os.getenv('FITSOL_EMAIL', 'reports@fitsol.green')
SENDER_PASSWORD = os.getenv('FITSOL_EMAIL_PASSWORD', 'your_app_password')
SENDER_NAME = "Fitsol Packaging Report"


def get_email_html_template():
    """Return the professional HTML email template"""
    return '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Your Packaging Optimization Report - Fitsol</title>
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f5f5f5;">

    <!-- Header -->
    <table width="100%" cellpadding="0" cellspacing="0" style="background: linear-gradient(135deg, #0a9e7e 0%, #087d63 100%); padding: 30px 0;">
        <tr>
            <td align="center">
                <img src="cid:fitsol_logo" alt="Fitsol" style="height: 40px; margin-bottom: 10px;">
                <h1 style="color: white; margin: 10px 0; font-size: 28px; font-weight: 600;">Your Packaging Optimization Report</h1>
                <p style="color: #e0f7f3; margin: 5px 0; font-size: 16px;">Sustainable · Cost-Effective · Optimized</p>
            </td>
        </tr>
    </table>

    <!-- Main Content -->
    <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 650px; margin: 30px auto; background: white; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); overflow: hidden;">

        <!-- Greeting -->
        <tr>
            <td style="padding: 40px 40px 20px 40px;">
                <h2 style="color: #333; font-size: 22px; margin: 0 0 15px 0;">Hello! 👋</h2>
                <p style="color: #555; line-height: 1.8; font-size: 16px; margin: 0;">
                    Thank you for choosing <strong style="color: #0a9e7e;">Fitsol</strong> for your packaging optimization needs. 
                    We've analyzed your requirements and prepared a comprehensive report with our recommendations.
                </p>
            </td>
        </tr>

        <!-- Key Highlights -->
        <tr>
            <td style="padding: 0 40px 20px 40px;">
                <div style="background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); border-left: 4px solid #0a9e7e; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #0a9e7e; margin: 0 0 15px 0; font-size: 18px;">📊 Key Highlights</h3>
                    <table width="100%" cellpadding="8" cellspacing="0">
                        <tr>
                            <td style="color: #555; font-size: 15px;">✓ Recommended Box Type:</td>
                            <td style="color: #333; font-weight: 600; text-align: right; font-size: 15px;">{{BOX_TYPE}}</td>
                        </tr>
                        <tr>
                            <td style="color: #555; font-size: 15px;">✓ Parts per Box:</td>
                            <td style="color: #333; font-weight: 600; text-align: right; font-size: 15px;">{{PARTS_PER_BOX}}</td>
                        </tr>
                        <tr>
                            <td style="color: #555; font-size: 15px;">✓ Cost per Part:</td>
                            <td style="color: #0a9e7e; font-weight: 700; text-align: right; font-size: 16px;">₹{{COST_PER_PART}}</td>
                        </tr>
                        <tr>
                            <td style="color: #555; font-size: 15px;">✓ All Item Packaging Cost:</td>
                            <td style="color: #0a9e7e; font-weight: 700; text-align: right; font-size: 16px;">₹{{ANNUAL_COST}}</td>
                        </tr>
                        <tr>
                            <td style="color: #555; font-size: 15px;">✓ Box Utilization:</td>
                            <td style="color: #22c55e; font-weight: 600; text-align: right; font-size: 15px;">{{BOX_UTILIZATION}}%</td>
                        </tr>
                    </table>
                </div>
            </td>
        </tr>

        <!-- Report Attachment -->
        <tr>
            <td style="padding: 0 40px 30px 40px;">
                <p style="color: #555; line-height: 1.8; font-size: 15px; margin: 0 0 20px 0;">
                    📎 Please find your detailed optimization report attached to this email. The report includes:
                </p>
                <ul style="color: #555; line-height: 2; font-size: 15px; margin: 0; padding-left: 20px;">
                    <li>Complete box specifications and dimensions</li>
                    <li>Insert design with visual layouts</li>
                    <li>Cost breakdown and weight analysis</li>
                    <li>Alternative packaging options</li>
                    <li>Sustainability metrics</li>
                </ul>
            </td>
        </tr>

        <!-- CTA Section -->
        <tr>
            <td style="padding: 0 40px 40px 40px; text-align: center;">
                <div style="background: #f8f9fa; padding: 25px; border-radius: 8px; margin: 20px 0;">
                    <p style="color: #555; font-size: 15px; margin: 0 0 15px 0;">
                        Need help implementing this solution or want to discuss customizations?
                    </p>
                    <a href="https://www.fitsol.green/contactus" style="display: inline-block; background: linear-gradient(135deg, #0a9e7e 0%, #087d63 100%); color: white; padding: 14px 35px; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 16px; box-shadow: 0 4px 12px rgba(10, 158, 126, 0.3);">
                        Talk to Our Expert →
                    </a>
                </div>
            </td>
        </tr>

        <!-- Footer Message -->
        <tr>
            <td style="padding: 0 40px 40px 40px; border-top: 1px solid #e5e7eb;">
                <p style="color: #666; font-size: 14px; line-height: 1.6; margin: 20px 0 0 0;">
                    <strong>Why choose Fitsol?</strong><br>
                    We combine AI-powered optimization with deep industry expertise to deliver packaging solutions that reduce costs, minimize waste, and support your sustainability goals.
                </p>
            </td>
        </tr>

    </table>

    <!-- Footer -->
    <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 650px; margin: 0 auto 30px auto;">
        <tr>
            <td style="padding: 30px; text-align: center;">
                <img src="https://fitsol.green/_next/static/media/logo.1707669a.svg" alt="Fitsol" style="height: 30px; margin-bottom: 15px; opacity: 0.7;">

                <p style="color: #666; font-size: 14px; margin: 10px 0;">
                    <strong>Fitsol Green Solutions</strong><br>
                    Sustainable Packaging & Logistics Optimization
                </p>

                <div style="margin: 20px 0;">
                    <a href="https://www.fitsol.green" style="color: #0a9e7e; text-decoration: none; margin: 0 10px; font-size: 14px;">🌐 Website</a>
                    <span style="color: #ddd;">|</span>
                    <a href="mailto:info@fitsol.green" style="color: #0a9e7e; text-decoration: none; margin: 0 10px; font-size: 14px;">✉️ Contact</a>
                    <span style="color: #ddd;">|</span>
                    <a href="https://www.fitsol.green/aboutus" style="color: #0a9e7e; text-decoration: none; margin: 0 10px; font-size: 14px;">ℹ️ About Us</a>
                </div>

                <p style="color: #999; font-size: 12px; margin: 20px 0 0 0; line-height: 1.6;">
                    This report is confidential and intended solely for the recipient.<br>
                    © 2025 Fitsol. All rights reserved.
                </p>
            </td>
        </tr>
    </table>

</body>
</html>'''


def extract_job_data(job):
    """
    Extract relevant data from job document for email template

    Args:
        job: Job document from MongoDB

    Returns:
        dict: Extracted data with default values if not found
    """
    try:
        # Default values
        data = {
            'box_type': 'N/A',
            'parts_per_box': 'N/A',
            'cost_per_part': 'N/A',
            'annual_cost': 'N/A',
            'box_utilization': 'N/A'
        }

        # Check if job has successful response
        if not job.get('response'):
            logger.warning("Job has no response data")
            return data

        response = job['response']

        # Check success flag
        if not response.get('success'):
            logger.warning("Job response was not successful")
            return data

        # Navigate to recommendedOuterBox
        rec_data = response.get('data', {}).get('recommendedOuterBox', {})

        if not rec_data:
            logger.warning("No recommendedOuterBox data found")
            return data

        # Extract box type
        data['box_type'] = rec_data.get('boxType', 'N/A')

        # Extract parts per box
        data['parts_per_box'] = str(rec_data.get('total_parts_in_box', 'N/A'))

        # Extract and format cost per part
        cost_per_part = rec_data.get('cost_per_part')
        if cost_per_part and isinstance(cost_per_part, (int, float)):
            data['cost_per_part'] = f"{cost_per_part:.2f}"

        # Extract and format annual cost
        annual_cost = rec_data.get('annual_cost')
        if annual_cost and isinstance(annual_cost, (int, float)):
            data['annual_cost'] = f"{annual_cost:,.0f}"

        # Extract and format box utilization
        box_utilization = rec_data.get('Box Used %')
        if box_utilization and isinstance(box_utilization, (int, float)):
            data['box_utilization'] = f"{box_utilization:.1f}"

        logger.info(f"✅ Successfully extracted job data: {data['box_type']}, {data['parts_per_box']} parts")
        return data

    except Exception as e:
        logger.error(f"❌ Error extracting job data: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'box_type': 'N/A',
            'parts_per_box': 'N/A',
            'cost_per_part': 'N/A',
            'annual_cost': 'N/A',
            'box_utilization': 'N/A'
        }


def send_report_email(job, recipient_email, attachment_path, attachment_filename):
    """
    Send packaging optimization report email with attachment

    Args:
        job: Job document from MongoDB
        recipient_email: Recipient email address (from job.user_email)
        attachment_path: Path to report file (PDF/CSV/JSON/HTML)
        attachment_filename: Original filename of attachment

    Returns:
        dict: {'success': bool, 'error': str (if failed)}
    """
    try:
        logger.info(f"📧 Preparing email for {recipient_email}")

        # Extract data from job
        job_data = extract_job_data(job)

        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"📦Your Packaging Optimization Report by Fitsol"
        msg['From'] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
        msg['To'] = recipient_email


        logo_path = os.path.join(IMAGE_DIR , "logo.png")  # place logo.png in same dir
        if os.path.exists(logo_path):
            with open(logo_path, "rb") as f:
                logo = MIMEImage(f.read())
                logo.add_header("Content-ID", "<fitsol_logo>")
                logo.add_header("Content-Disposition", "inline", filename="logo.png")
                msg.attach(logo)
        else:
            logger.warning("⚠️ Logo file not found, skipping inline logo")

        # Render HTML template with data
        html_template = get_email_html_template()
        html_content = html_template
        html_content = html_content.replace('{{BOX_TYPE}}', str(job_data['box_type']))
        html_content = html_content.replace('{{PARTS_PER_BOX}}', str(job_data['parts_per_box']))
        html_content = html_content.replace('{{COST_PER_PART}}', str(job_data['cost_per_part']))
        html_content = html_content.replace('{{ANNUAL_COST}}', str(job_data['annual_cost']))
        html_content = html_content.replace('{{BOX_UTILIZATION}}', str(job_data['box_utilization']))

        # Plain text version (fallback)
        plain_text = f"""
═══════════════════════════════════════════════════════════
                    FITSOL GREEN SOLUTIONS
         Your Packaging Optimization Report is Ready!
═══════════════════════════════════════════════════════════

Hello! 👋

Thank you for choosing Fitsol for your packaging optimization needs.
We've completed the analysis and prepared a comprehensive report.


📊 KEY HIGHLIGHTS
─────────────────────────────────────────────────────────

✓ Recommended Box Type:  {job_data['box_type']}
✓ Parts per Box:         {job_data['parts_per_box']}
✓ Cost per Part:         ₹{job_data['cost_per_part']}
✓ Annual Cost:           ₹{job_data['annual_cost']}
✓ Box Utilization:       {job_data['box_utilization']}%


📎 Your detailed report is attached to this email.


🤝 NEED HELP?
─────────────────────────────────────────────────────────

Have questions about implementing this solution?
Visit: https://www.fitsol.green/contact
Email: info@fitsol.green


─────────────────────────────────────────────────────────
FITSOL GREEN SOLUTIONS
Website: https://www.fitsol.green

© 2025 Fitsol. All rights reserved.
─────────────────────────────────────────────────────────
        """

        # Attach both text versions
        part1 = MIMEText(plain_text, 'plain')
        part2 = MIMEText(html_content, 'html')
        msg.attach(part1)
        msg.attach(part2)

        # Attach report file
        if os.path.exists(attachment_path):
            logger.info(f"📎 Attaching file: {attachment_filename}")

            with open(attachment_path, 'rb') as f:
                file_extension = attachment_filename.rsplit('.', 1)[1].lower() if '.' in attachment_filename else ''

                # Determine MIME type
                mime_types = {
                    'pdf': 'pdf',
                    'csv': 'csv',
                    'json': 'json',
                    'html': 'html'
                }
                mime_subtype = mime_types.get(file_extension, 'octet-stream')

                attachment = MIMEApplication(f.read(), _subtype=mime_subtype)

                # Set filename for attachment
                safe_box_type = job_data['box_type'].replace(' ', '_').replace('/', '_')
                new_filename = f'Fitsol_Report_{safe_box_type}.{file_extension}'

                attachment.add_header(
                    'Content-Disposition',
                    'attachment',
                    filename=new_filename
                )
                msg.attach(attachment)

                logger.info(f"✅ Attachment added: {new_filename}")
        else:
            logger.warning(f"⚠️ Attachment file not found: {attachment_path}")

        # Send email via SMTP
        logger.info(f"📨 Sending email via {SMTP_SERVER}:{SMTP_PORT}")

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        logger.info(f"✅ Report email sent successfully to {recipient_email}")

        return {
            'success': True,
            'message': f'Email sent to {recipient_email}'
        }

    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"❌ SMTP Authentication failed: {str(e)}")
        return {
            'success': False,
            'error': 'Email authentication failed. Check SMTP credentials in environment variables.'
        }

    except smtplib.SMTPException as e:
        logger.error(f"❌ SMTP error: {str(e)}")
        return {
            'success': False,
            'error': f'Failed to send email: {str(e)}'
        }

    except Exception as e:
        logger.error(f"❌ Error sending email: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e)
        }


def send_email(to_email, subject, body):
    """
    Send a simple email (for OTP, etc.)

    Args:
        to_email: Recipient email address
        subject: Email subject
        body: HTML body content

    Returns:
        dict: {'success': bool, 'error': str (if failed)}
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
        msg['To'] = to_email

        # Attach HTML body
        html_part = MIMEText(body, 'html')
        msg.attach(html_part)

        # Send email via SMTP
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        logger.info(f"✅ Email sent successfully to {to_email}")
        return {'success': True}

    except Exception as e:
        logger.error(f"❌ Error sending email: {str(e)}")
        return {'success': False, 'error': str(e)}