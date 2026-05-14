import streamlit as st
import pdfplumber
import re
import json

st.set_page_config(page_title="Invoice Automation POC")

st.title("Invoice Automation POC")
st.write("Upload a vendor invoice PDF and extract basic invoice details.")

uploaded_file = st.file_uploader(
    "Upload Invoice PDF",
    type=["pdf"]
)


def extract_invoice_no(text):
    patterns = [
        r"(invoice|bill)\s*(no|number|#)\s*[:\-]?\s*([A-Z0-9\-\/]+)",
        r"(tax invoice no)\s*[:\-]?\s*([A-Z0-9\-\/]+)",
        r"(order id|order no|order number)\s*[:\-]?\s*([A-Z0-9\-\/]+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(match.lastindex)

    return "Not Found"


def extract_date(text):

    patterns = [
        r"\b(\d{2}[\/\-]\d{2}[\/\-]\d{4})\b",
        r"\b(\d{4}[\/\-]\d{2}[\/\-]\d{2})\b"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:
            return match.group(1)

    return "Not Found"


def extract_gstin(text):

    match = re.search(
        r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d[Z]{1}[A-Z0-9]{1}\b",
        text
    )

    return match.group(0) if match else "Not Found"


def extract_amount(text):

    patterns = [
        r"total amount[^\d]*(\d+\.\d{2})",
        r"amount payable[^\d]*(\d+\.\d{2})",
        r"invoice total[^\d]*(\d+\.\d{2})",
        r"net amount[^\d]*(\d+\.\d{2})"
    ]

    for pattern in patterns:

        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1)

    return "Not Found"

def extract_date(text):
    patterns = [
        r"\b(\d{2}[\/\-]\d{2}[\/\-]\d{4})\b",
        r"\b(\d{4}[\/\-]\d{2}[\/\-]\d{2})\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)

    return "Not Found"

def validate_gstin(gstin):

    if gstin == "Not Found":
        return "GSTIN not found"

    if re.match(
        r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d[Z]{1}[A-Z0-9]{1}$",
        gstin
    ):
        return "Valid GSTIN format"

    return "Invalid GSTIN format"


if uploaded_file is not None:

    st.success("Invoice Uploaded Successfully")

    text = ""

    with pdfplumber.open(uploaded_file) as pdf:

        for page in pdf.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

    st.subheader("Extracted Invoice Text")

    st.text_area(
        "Invoice Content",
        text,
        height=300
    )

    invoice_no = extract_invoice_no(text)
    invoice_date = extract_date(text)
    gstin = extract_gstin(text)
    total_amount = extract_amount(text)

    st.subheader("Extracted Fields")

    st.write("Invoice Number:", invoice_no)
    st.write("Invoice Date:", invoice_date)
    st.write("GSTIN:", gstin)
    st.write("Total Amount:", total_amount)

    st.subheader("Validation Result")

    st.write(
        "GSTIN Validation:",
        validate_gstin(gstin)
    )

    invoice_json = {
        "invoice_no": invoice_no,
        "invoice_date": invoice_date,
        "supplier_gstin": gstin,
        "total_amount": total_amount,
        "status": "VALIDATION_PENDING"
    }

    st.subheader("Standard Invoice JSON")

    st.json(invoice_json)

    st.download_button(
        label="Download JSON",
        data=json.dumps(invoice_json, indent=4),
        file_name="invoice_data.json",
        mime="application/json"
    )