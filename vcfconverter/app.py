from flask import Flask, render_template, request, send_file
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["file"]

        if file.filename == "":
            return "No file selected"

        xlsx_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(xlsx_path)

        # Read Excel
        df = pd.read_excel(xlsx_path)

        vcf_path = os.path.join(OUTPUT_FOLDER, "contacts.vcf")

        with open(vcf_path, "w", encoding="utf-8") as vcf:
            for index, row in df.iterrows():
                phone = str(row["Phone"]).strip()

                if phone.lower() == "nan" or phone == "":
                    continue

                name = f"Contact {index + 1}"

                vcf.write("BEGIN:VCARD\n")
                vcf.write("VERSION:3.0\n")
                vcf.write(f"N:{name};;;;\n")
                vcf.write(f"FN:{name}\n")
                vcf.write(f"TEL;TYPE=CELL:{phone}\n")
                vcf.write("END:VCARD\n\n")

        return send_file(vcf_path, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
