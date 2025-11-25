"""
PDF agreement generation module for EAsyAnon Audit System
Generates Terms of Use documents with user information embedded using ReportLab
"""

import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def generate_agreement(json_data, output_path):
    """
    Generate a PDF agreement document with Terms of Use for EAsyAnon Audit System

    Args:
        json_data (dict): User information containing name, address details
        output_path (str): File path where the PDF will be saved

    Returns:
        None (generates PDF file at specified path)

    Raises:
        Exception: If PDF generation fails
    """
    try:
        ## Ensure the output directory exists before creating the PDF file
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        ## Create a PDF document using ReportLab's SimpleDocTemplate
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []                              # List to hold all PDF elements (paragraphs, spacers, etc.)

        ## Define text styles for different heading levels and body text
        styles = getSampleStyleSheet()
        title_style = styles['Heading1']       # Main title style
        title_style.fontName = 'Helvetica-Bold'
        title_style.fontSize = 18

        heading_style = styles['Heading2']     # Section heading style
        heading_style.fontName = 'Helvetica-Bold'
        heading_style.fontSize = 14

        subheading_style = styles['Heading3']  # Subsection heading style
        subheading_style.fontName = 'Helvetica-Bold'
        subheading_style.fontSize = 12

        normal_style = styles['Normal']        # Body text style
        normal_style.fontName = 'Helvetica'


        ## Define agreement content structure with all Terms of Use sections
        agreement_sections = [
            {
                "title": "Terms of Use for EAsyAnon Audit System",
                "content": "Version 1.0 – As of: 16. September 2025"
            },
            {
                "title": "1. General Provisions",
                "content": (
                    "<b>1.1 Scope</b><br/>"
                    "These Terms of Use govern the use of the EAsyAnon Audit System (\"Software\"), provided by Deggendorf Institute of Technology. The Audit System consists of two components:<br/>"
                    "• <b>Automatic Audit System</b> (local software)<br/>"
                    "• <b>Crowd-Sourced Peer Review System</b> (online platform)<br/>"
                    "<br/><b>1.2 Contracting Parties</b><br/>"
                    "• <b>Provider:</b> Deggendorf Institute of Technology, Dieter-Görlitz-Platz 1, 94469 Deggendorf<br/>"
                    f"• <b>User:</b> {json_data['first_name']} {json_data['last_name']} at {json_data['street_address']} {json_data['house_number']}, {json_data['postal_zip_code']} {json_data['city']}, {json_data['country']}<br/>"  # User details from json_data
                    "• <b>Reviewer:</b> Registered experts for the Peer Review System<br/>"
                    "<br/><b>1.3 Conclusion of Contract</b><br/>"
                    "The contract is concluded by using the software. By first use, the user fully accepts these terms."
                )
            },
            {
                "title": "2. Scope of Services",
                "content": (
                    "<b>2.1 Automatic Audit System</b><br/>"
                    "<b>Functionality:</b><br/>"
                    "• Local calculation of k-anonymity, l-diversity, t-closeness<br/>"
                    "• Extended risk analysis (uniqueness, uniformity, correlation)<br/>"
                    "• Import of anonymised CSV files<br/>"
                    "• Metadata analysis<br/>"
                    "• Upload preparation for peer review<br/>"
                    "<br/><b>Availability:</b><br/>"
                    "• Local software, no online connection required for basic functions<br/>"
                    "• Internet required only for peer review upload and attribute scoring<br/>"
                    "<br/><b>2.2 Crowd-Sourced Peer Review System</b><br/>"
                    "<b>Functionality:</b><br/>"
                    "• Expert-based evaluation of anonymised datasets<br/>"
                    "• Reviewer management and assignment<br/>"
                    "• Tracking system for review status<br/>"
                    "• Download of review results<br/>"
                    "<br/><b>Availability:</b><br/>"
                    "• Target availability: 90%<br/>"
                    "• Review process within 30 calendar days"
                )
            },
            {
                "title": "3. Data Processing Agreement (DPA)",
                "content": (
                    "<b>3.1 Necessity of the DPA</b><br/>"
                    "<b>IMPORTANT:</b> When using the Peer Review System, a Data Processing Agreement in accordance with Art. 28 GDPR is automatically concluded, because:<br/>"
                    "• Reviewers may gain access to insufficiently anonymised data<br/>"
                    "• Legally compliant data transfer must be ensured<br/>"
                    "• Reviewers must act under instructions<br/>"
                    "<br/><b>3.2 Content of the DPA</b><br/>"
                    "The DPA regulates:<br/>"
                    "• Binding instructions for reviewers<br/>"
                    "• Data security and confidentiality<br/>"
                    "• Deletion after review completion<br/>"
                    "• Sub-processors (reviewers)<br/>"
                    "• Data protection impact assessment<br/>"
                    "<br/><b>3.3 Conclusion of the DPA</b><br/>"
                    "The DPA is automatically concluded by:<br/>"
                    "• Uploading a dataset for peer review<br/>"
                    "• Agreeing to the Terms of Use<br/>"
                    "• Confirming the privacy policy"
                )
            },
            {
                "title": "4. User Rights and Obligations",
                "content": (
                    "<b>4.1 License</b><br/>"
                    "The software is provided under the GNU Lesser General Public License (LGPL).<br/>"
                    "<br/><b>4.2 Permitted Use</b><br/>"
                    "• Local execution of automatic audits<br/>"
                    "• Upload of anonymised datasets for peer review<br/>"
                    "• Use of review results for publication decisions<br/>"
                    "• Scientific and commercial use<br/>"
                    "<br/><b>4.3 Prohibited Use</b><br/>"
                    "• Upload of personal data without adequate anonymisation<br/>"
                    "• Manipulation of audit algorithms<br/>"
                    "• Misuse of the review system<br/>"
                    "• Breach of reviewer confidentiality<br/>"
                    "<br/><b>4.4 Special Obligations for Health Data</b><br/>"
                    "When processing health data:<br/>"
                    "• Release from medical confidentiality required<br/>"
                    "• Additional consent declarations from affected individuals<br/>"
                    "• Increased due diligence in anonymisation<br/>"
                    "• Consultation of data protection experts recommended"
                )
            },
            {
                "title": "5. Data Protection and Processing",
                "content": (
                    "<b>5.1 Local Processing</b><br/>"
                    "• Automatic audit takes place entirely locally<br/>"
                    "• No transfer of raw data to servers<br/>"
                    "• Only metadata and risk indicators are transmitted<br/>"
                    "<br/><b>5.2 Peer Review Processing</b><br/>"
                    "• Upload of anonymised datasets for review purposes<br/>"
                    "• Transfer only after passing the automatic audit<br/>"
                    "• Reviewers receive only subsets of the data<br/>"
                    "• Automatic deletion after review completion"
                )
            },
            {
                "title": "6. Reviewer System",
                "content": (
                    "<b>6.1 Reviewer Qualification</b><br/>"
                    "• Subject matter expertise in relevant domains<br/>"
                    "• Proven GDPR knowledge<br/>"
                    "• Signed confidentiality agreement<br/>"
                    "• Ongoing performance evaluation<br/>"
                    "<br/><b>6.2 Review Process</b><br/>"
                    "• Automatic assignment by subject area<br/>"
                    "• Maximum 30-day review period<br/>"
                    "• At least 3 reviewers per dataset<br/>"
                    "• Structured feedback system"
                )
            },
            {
                "title": "7. Warranty and Liability",
                "content": (
                    "<b>7.1 Disclaimer of Warranty</b><br/>"
                    "<b>IMPORTANT NOTICE:</b><br/>"
                    "• Audit results are recommendations, not guarantees<br/>"
                    "• No warranty for complete anonymity<br/>"
                    "• Final publication decision lies with the user<br/>"
                    "• No liability for re-identification risks<br/>"
                    "<br/><b>7.2 Exclusion of Liability</b><br/>"
                    "The provider is not liable for:<br/>"
                    "• Insufficient anonymisation despite positive audit<br/>"
                    "• Data protection violations by the user<br/>"
                    "• Damages due to incorrect review results<br/>"
                    "• Delays in the review process<br/>"
                    "• Breach of medical confidentiality<br/>"
                    "<br/><b>7.3 Limitation of Liability</b><br/>"
                    "Liability is limited to:<br/>"
                    "• Intent and gross negligence<br/>"
                    "• Exclusion of consequential damages<br/>"
                    "<br/><b>7.4 User Responsibility</b><br/>"
                    "The user alone is responsible for:<br/>"
                    "• Quality of anonymisation before upload<br/>"
                    "• Compliance with legal requirements<br/>"
                    "• Obtaining necessary consents<br/>"
                    "• Release from medical confidentiality (for health data)<br/>"
                    "• Final publication decision"
                )
            },
            {
                "title": "8. Technical Requirements",
                "content": (
                    "<b>8.1 Automatic Audit System</b><br/>"
                    "<b>Client-side:</b><br/>"
                    "• Windows 11 or higher<br/>"
                    "• 8 GB RAM, quad-core CPU<br/>"
                    "• DirectX 12 compatible GPU<br/>"
                    "• 64 GB storage<br/>"
                    "<br/><b>8.2 Peer Review System</b><br/>"
                    "<b>Client-side:</b><br/>"
                    "• Chromium-based browser<br/>"
                    "• Internet connection required<br/>"
                    "• Standard hardware requirements"
                )
            },
            {
                "title": "9. Term and Termination",
                "content": (
                    "<b>9.1 Term</b><br/>"
                    "This agreement applies indefinitely from the start of use.<br/>"
                    "<br/><b>9.2 Termination</b><br/>"
                    "• Possible at any time without notice by either party<br/>"
                    "• Immediate termination in case of breach of contract<br/>"
                    "• Ongoing reviews will be completed"
                )
            },
            {
                "title": "10. Special Provisions",
                "content": (
                    "<b>10.1 Tracking System</b><br/>"
                    "• Unique tracking numbers for each review<br/>"
                    "• Status tracking via web interface<br/>"
                    "• Optional email notifications<br/>"
                    "<br/><b>10.2 Data Retention</b><br/>"
                    "• Review data: 12 months<br/>"
                    "• Audit logs: 12 months<br/>"
                    "• Tracking information: 12 months<br/>"
                    "• Automatic deletion after expiry<br/>"
                    "<br/><b>10.3 Quality Assurance</b><br/>"
                    "• Continuous improvement of algorithms<br/>"
                    "• Reviewer performance monitoring<br/>"
                    "• Feedback integration into system updates"
                )
            },
            {
                "title": "11. Amendments to the Terms of Use",
                "content": (
                    "<b>11.1 Right of Amendment</b><br/>"
                    "• Announcement at least 30 days before entry into force<br/>"
                    "• User's right to object<br/>"
                    "• In case of objection: termination of the usage relationship"
                )
            },
            {
                "title": "12. Final Provisions",
                "content": (
                    "<b>12.1 Applicable Law</b><br/>"
                    "German law applies, excluding the UN Convention on Contracts for the International Sale of Goods.<br/>"
                    "<br/><b>12.2 Place of Jurisdiction</b><br/>"
                    "Place of jurisdiction is Deggendorf, Germany.<br/>"
                    "<br/><b>12.3 Severability Clause</b><br/>"
                    "If individual provisions are invalid, the remainder of the agreement remains valid.<br/>"
                    "<br/><b>12.4 Contact</b><br/>"
                    "<b>Support and questions:</b><br/>"
                    "• Email: info-easyanon@th-deg.de<br/>"
                    "• Website: https://www.easyanon.de<br/>"
                    "<br/><b>Important Recommendation:</b> When processing health data or other particularly sensitive data, consult a qualified data protection expert and lawyer before using the Peer Review System. Ensure that all necessary consents and releases from medical confidentiality are obtained.<br/>"
                    "These Terms of Use were created on 16. September 2025 and take effect immediately."
                )
            }
        ]

        ## Iterate through all agreement sections and add them to the PDF document
        for section in agreement_sections:
            if section["title"] == "Terms of Use for EAsyAnon Audit System":
                ## Handle main title section differently - larger font and spacing
                title = Paragraph(section["title"], title_style)
                story.append(title)
                story.append(Spacer(1, 12))         # Add spacing after title
                version_para = Paragraph(section["content"], normal_style)
                story.append(version_para)
                story.append(Spacer(1, 20))         # Add larger spacing after version info
            else:
                ## Add page breaks before specific sections for better document layout
                if section["title"] in ["3. Data Processing Agreement (DPA)", "5. Data Protection and Processing", "11. Final Provisions"]:
                    story.append(PageBreak())

                ## Add section heading
                section_title = Paragraph(section["title"], heading_style)
                story.append(section_title)
                story.append(Spacer(1, 12))         # Add spacing after heading

                ## Add section content with HTML formatting preserved (bold tags, line breaks)
                content_para = Paragraph(section["content"], normal_style)
                story.append(content_para)
                story.append(Spacer(1, 16))         # Add spacing between sections

        ## Build and save the PDF document
        doc.build(story)
        print(f"PDF successfully generated at: {output_path}")

    except Exception as e:
        print(f"Error generating PDF: {e}")
        raise e

## Main execution block for testing the agreement generation function
if __name__ == "__main__":
    ## Sample user data for testing PDF generation
    personal_details = {
        "first_name": "John",
        "last_name": "Doe",
        "street_address": "123 Main St",
        "house_number": "",                     # House number can be empty if included in street_address
        "city": "Anytown",
        "state_province": "AnyState",
        "postal_zip_code": "12345",
        "country": "USA"
    }

    ## Generate timestamped filename to avoid overwriting previous test PDFs
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f'agreement/agreement_{timestamp}.pdf'

    ## Ensure the output directory exists before generating PDF
    os.makedirs('agreement', exist_ok=True)

    ## Generate the agreement PDF
    generate_agreement(personal_details, output_path)
