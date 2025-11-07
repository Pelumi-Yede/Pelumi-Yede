"""
Email generation and sending module.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from datetime import datetime, timedelta
import os

from src.models import Grant
from src.config import Config


class GrantEmailer:
    """Handles email generation and sending."""

    def __init__(self):
        self.config = Config

    def send_grant_digest(self, grants: List[Grant]) -> bool:
        """
        Send weekly grant digest email.

        Returns:
            True if email sent successfully, False otherwise
        """
        if not grants:
            return self._send_no_grants_email()

        # Generate email content
        html_content = self._generate_html_email(grants)
        text_content = self._generate_text_email(grants)

        # Prepare email
        subject = f"💰 {len(grants)} New Grant{'' if len(grants) == 1 else 's'} for Vizible Africa - {datetime.now().strftime('%B %d, %Y')}"

        # Send email based on configured method
        if Config.DRY_RUN:
            print("\n" + "="*80)
            print("DRY RUN MODE - Email would be sent:")
            print("="*80)
            print(f"To: {Config.RECIPIENT_EMAIL}")
            print(f"Subject: {subject}")
            print("\n--- HTML CONTENT ---")
            print(html_content[:500] + "..." if len(html_content) > 500 else html_content)
            print("="*80)
            return True

        try:
            if Config.EMAIL_METHOD == 'sendgrid':
                return self._send_via_sendgrid(subject, html_content, text_content)
            elif Config.EMAIL_METHOD == 'gmail_smtp':
                return self._send_via_gmail_smtp(subject, html_content, text_content)
            else:
                print(f"Error: Unknown email method '{Config.EMAIL_METHOD}'")
                return False
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    def _send_no_grants_email(self) -> bool:
        """Send email when no new grants are found."""
        subject = f"No New Grants This Week - {datetime.now().strftime('%B %d, %Y')}"

        html_content = """
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                <h1 style="color: white; margin: 0;">💰 Weekly Grant Digest</h1>
                <p style="color: #f0f0f0;">Vizible Africa</p>
            </div>

            <div style="padding: 30px; background: white;">
                <p>Hi Dami,</p>
                <p>No new grant opportunities were found this week that match Vizible Africa's criteria.</p>
                <p>The system will continue searching and will send you an update next Friday.</p>

                <p style="font-size: 12px; color: #999; margin-top: 30px;">
                    Next digest: {next_week}
                </p>
            </div>
        </body>
        </html>
        """.format(next_week=(datetime.now() + timedelta(days=7)).strftime('%B %d, %Y'))

        text_content = f"No new grant opportunities found this week. Next update: {(datetime.now() + timedelta(days=7)).strftime('%B %d, %Y')}"

        if Config.DRY_RUN:
            print(f"DRY RUN: Would send 'no grants' email to {Config.RECIPIENT_EMAIL}")
            return True

        try:
            if Config.EMAIL_METHOD == 'sendgrid':
                return self._send_via_sendgrid(subject, html_content, text_content)
            elif Config.EMAIL_METHOD == 'gmail_smtp':
                return self._send_via_gmail_smtp(subject, html_content, text_content)
            return False
        except Exception as e:
            print(f"Error sending 'no grants' email: {e}")
            return False

    def _send_via_sendgrid(self, subject: str, html_content: str, text_content: str) -> bool:
        """Send email via SendGrid API."""
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail, Email, To, Content

            message = Mail(
                from_email=Email(Config.RECIPIENT_EMAIL),  # Use same email as sender
                to_emails=To(Config.RECIPIENT_EMAIL),
                subject=subject,
                html_content=Content("text/html", html_content),
                plain_text_content=Content("text/plain", text_content)
            )

            sg = SendGridAPIClient(Config.SENDGRID_API_KEY)
            response = sg.send(message)

            print(f"Email sent successfully via SendGrid (status: {response.status_code})")
            return response.status_code in [200, 201, 202]

        except Exception as e:
            print(f"SendGrid error: {e}")
            return False

    def _send_via_gmail_smtp(self, subject: str, html_content: str, text_content: str) -> bool:
        """Send email via Gmail SMTP."""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = Config.GMAIL_USER
            msg['To'] = Config.RECIPIENT_EMAIL

            # Attach both plain text and HTML versions
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')
            msg.attach(part1)
            msg.attach(part2)

            # Send email
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(Config.GMAIL_USER, Config.GMAIL_APP_PASSWORD)
                server.send_message(msg)

            print(f"Email sent successfully via Gmail SMTP")
            return True

        except Exception as e:
            print(f"Gmail SMTP error: {e}")
            return False

    def _generate_html_email(self, grants: List[Grant]) -> str:
        """Generate HTML email content."""
        grants_html = ""

        for i, grant in enumerate(grants, 1):
            # Generate category badges
            badges_html = ""
            for category in grant.categories:
                badges_html += f'<span style="background: #e3f2fd; padding: 3px 8px; border-radius: 3px; margin-right: 5px; font-size: 12px;">{category}</span>'

            # Format eligibility
            eligibility_html = ""
            if grant.eligibility:
                eligibility_html = "<br>".join([f"• {item}" for item in grant.eligibility[:5]])

            # Format requirements
            requirements_html = ""
            if grant.requirements:
                requirements_html = "<br>".join([f"• {item}" for item in grant.requirements[:5]])

            # Highlight deadline in red
            deadline_html = f'<span style="color: #d32f2f; font-weight: bold; font-size: 18px;">{grant.deadline_text or "See website for deadline"}</span>'

            grant_html = f"""
            <div style="background: #f8f9fa; padding: 20px; margin: 20px 0; border-left: 4px solid #4CAF50;">
                <h3 style="margin-top: 0; color: #333;">{i}. {grant.title}</h3>
                <div style="margin: 10px 0;">
                    {badges_html}
                </div>

                <p><strong>Organization:</strong> {grant.organization}</p>
                {f'<p><strong>Amount:</strong> {grant.amount}</p>' if grant.amount else ''}
                <p><strong>⏰ Deadline:</strong> {deadline_html}</p>

                <p><strong>Description:</strong><br>{grant.description[:300]}{'...' if len(grant.description) > 300 else ''}</p>

                {f'<p><strong>Eligibility:</strong><br>{eligibility_html}</p>' if eligibility_html else ''}
                {f'<p><strong>Requirements:</strong><br>{requirements_html}</p>' if requirements_html else ''}

                <a href="{grant.url}"
                   style="background: #4CAF50; color: white; padding: 10px 20px;
                          text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 10px;">
                    View Grant Details →
                </a>
            </div>
            """
            grants_html += grant_html

        next_week = (datetime.now() + timedelta(days=7)).strftime('%B %d, %Y')

        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; background: #f5f5f5;">

            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                <h1 style="color: white; margin: 0;">💰 Weekly Grant Digest</h1>
                <p style="color: #f0f0f0; font-size: 16px;">Vizible Africa - {datetime.now().strftime('%B %d, %Y')}</p>
            </div>

            <div style="padding: 30px; background: white;">
                <p style="font-size: 16px;">Hi Dami,</p>
                <p style="font-size: 16px;">Here are <strong>{len(grants)} new grant opportunit{"y" if len(grants) == 1 else "ies"}</strong> for Vizible Africa this week:</p>

                {grants_html}

                <hr style="border: none; border-top: 1px solid #e0e0e0; margin: 30px 0;">

                <div style="background: #e8f5e9; padding: 15px; border-radius: 5px;">
                    <p style="font-size: 14px; color: #2e7d32; margin: 0;"><strong>Why Vizible Africa Qualifies:</strong></p>
                    <p style="font-size: 14px; color: #2e7d32; margin: 5px 0;">
                        ✅ Woman founder (Dami)<br>
                        ✅ Canadian citizen<br>
                        ✅ Nigerian/African founder<br>
                        ✅ Media publication (digital, podcast, video)<br>
                        ✅ Focus on African tech ecosystem
                    </p>
                </div>

                <p style="font-size: 12px; color: #999; margin-top: 30px;">
                    This is your automated weekly grant digest.<br>
                    Next update: <strong>{next_week}</strong>
                </p>
            </div>

            <div style="background: #333; color: white; padding: 20px; text-align: center;">
                <p style="margin: 0; font-size: 12px;">
                    Vizible Africa Grant Finder<br>
                    Automated grant discovery system
                </p>
            </div>
        </body>
        </html>
        """

        return html

    def _generate_text_email(self, grants: List[Grant]) -> str:
        """Generate plain text email content (fallback)."""
        text = f"""
WEEKLY GRANT DIGEST - {datetime.now().strftime('%B %d, %Y')}
Vizible Africa

Hi Dami,

Here are {len(grants)} new grant opportunities for Vizible Africa this week:

"""

        for i, grant in enumerate(grants, 1):
            text += f"""
{i}. {grant.title}
   Organization: {grant.organization}
   {'Amount: ' + grant.amount if grant.amount else ''}
   Deadline: {grant.deadline_text or 'See website'}
   URL: {grant.url}

   Description: {grant.description[:200]}{'...' if len(grant.description) > 200 else ''}

   Categories: {', '.join(grant.categories)}

"""

        text += f"""
---
Why Vizible Africa Qualifies:
✓ Woman founder (Dami)
✓ Canadian citizen
✓ Nigerian/African founder
✓ Media publication (digital, podcast, video)
✓ Focus on African tech ecosystem

Next digest: {(datetime.now() + timedelta(days=7)).strftime('%B %d, %Y')}
"""

        return text
