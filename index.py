from flask import Flask, render_template, request, Response, redirect, jsonify
from appp import generate
import html
import time
from mistletoe import markdown
from fpdf import FPDF
from fpdf.fonts import FontFace, TextStyle
from fpdf.enums import Align

app = Flask(__name__)

def markdown_to_pdf_bytes(md_text: str, heading: str = "TLDW Summary") -> bytes:
    html_body = markdown(md_text)
    title_html = f'<h1><b>{html.escape(heading)}</b></h1>'
    html_content = f"{title_html}\n{html_body}"
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font(family="DINPro", style="", fname="assets/DINProLight.otf")
    pdf.add_font(family="DINPro", style="B", fname="assets/DINProBold.otf")
    pdf.add_font(family="DINPro", style="I", fname="assets/DINProItalic.otf")
    pdf.add_font(family="DINPro", style="BI", fname="assets/DINProBoldItalic.otf")
    pdf.set_font("DINPro", size=12)
    pdf.set_title("TLDW Summary of Video")
    pdf.set_char_spacing(0.5)
    pdf.set_creator("TLDW")
    tag_styles = { 
        'h1': TextStyle(l_margin=Align("CENTER"), font_family="DINPro", fill_color=(200,150,150), color=(150,0,0), font_size_pt=25, b_margin=1),
        'code': FontFace(family="DINPro", color=(100,0,0), fill_color=(200,150,150)),
        'pre': FontFace(family="DINPro", color=(100,0,0), fill_color=(200,150,150))
    }
    pdf.write_html(html_content, tag_styles=tag_styles)
    return bytes(pdf.output())

@app.route('/')
def index():
    return render_template('index.jinja')

@app.route('/summarize', methods=['POST'])
def summarize():
    if request.method == 'POST':
        youtube_link = request.form['youtube_link']
        additional_prompt = request.form['additional_prompt']
        
        if not youtube_link or "youtube.com" not in youtube_link and "youtu.be" not in youtube_link:
            return """
            <div class='summary-container'>
                <p style='color: #d9534f;'><strong>Error:</strong> Please enter a valid YouTube link.</p>
            </div>
            """, 400

        try:
            summary = generate(youtube_link, additional_prompt)
            return f"""
            <div class='summary-container'>
                <p id='summary-content'>{summary}</p>
                <button id='downloadBtn' onclick='downloadSummary()'>Download as PDF</button>
            </div>
            """
        except Exception as e:
            print(f"An error occurred: {e}")
            return f"""
            <div class='summary-container'>
                <p style='color: #d9534f;'><strong>Error:</strong> Could not generate summary. Please check the link or API key. Details: {e}</p>
            </div>
            """, 500
    else:
        return redirect('/')

@app.route('/download_pdf', methods=['POST'])
def download_pdf():
    data = request.get_json(force=True)
    markdown_text = data.get('markdown', '')
    heading = data.get('heading', 'TLDW Summary')
    if not markdown_text:
        return jsonify({"error": "No markdown provided"}), 400
    try:
        pdf_bytes = markdown_to_pdf_bytes(md_text=markdown_text, heading=heading)
        headers = {
            "Content-Type": "application/pdf",
            "Content-Disposition": f"attachment; filename=TLDW-summary-{int(time.time())}.pdf"
        }
        return Response(pdf_bytes, headers=headers)
    except Exception as e:
        print("FPDF2 PDF generation error:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')