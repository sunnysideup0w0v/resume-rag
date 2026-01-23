from langchain.document_loaders import PyPDFLoader


def extract_full_text_from_pdf(pdf_path: str) -> str:
    """
    PDF 전체 페이지를 하나의 텍스트로 합침
    """
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()

    full_text = "\n".join([p.page_content for p in pages])

    print(extract_full_text_from_pdf("resumes/sample.pdf")[:500])

    return full_text.strip()

#  def parse_resume_from_pdf(pdf_path: str) -> dict:
#     text = extract_full_text_from_pdf(pdf_path)
#     metadata = extract_resume_metadata(text)
#     return metadata

if __name__ == "__main__":
    result = extract_full_text_from_pdf("resumes/sample.pdf")
    print("==== PARSED RESULT ====")
    print(result)