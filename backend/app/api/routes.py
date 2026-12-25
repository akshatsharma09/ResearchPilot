import json
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pdf_servie import extract_pdf_content
from app.services.chunk_service import create_chunks

router=APIRouter()

PROJECT_ROOT=Path(__file__).resolve().parents[3]

UPLOAD_DIR=PROJECT_ROOT/"data"/"uploads"
PROCESSED_DIR=PROJECT_ROOT/"data"/"processed"

MAX_FILE_SIZE=20*1024*1024

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True,exist_ok=True)

@router.post("/papers/upload")
async def upload_research_paper(file:UploadFile=File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    content=await file.read(MAX_FILE_SIZE+1)

    if len(content)>MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 20 MB limit."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF."
        )

    try:
        extracted_data=extract_pdf_content(content)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if extracted_data["page_count"]==0:
        raise HTTPException(
            status_code=400,
            detail="The PDF contains no pages."
        )

    document_id=str(uuid.uuid4())

    chunks=create_chunks(
        extracted_data=extracted_data,
        document_id=document_id,
        chunk_size=220,
        overlap=40
    )

    extracted_data["chunks"]=chunks

    pdf_path=UPLOAD_DIR/f"{document_id}.pdf"
    json_path=PROCESSED_DIR/f"{document_id}.json"

    pdf_path.write_bytes(content)

    with open(json_path, "w", encoding="utf-8") as output:
        json.dump(
            extracted_data,
            output,
            ensure_ascii=False,
            indent=4
        )

    page_previews=[
        {
            "page_number":page["page_number"],
            "character_count":page["character_count"],
            "preview":page["text"][:300]
        }
        for page in extracted_data["pages"]
    ]

    return{
        "message":"Research paper processed successfully",
        "document_id":document_id,
        "filename":Path(file.filename).name,
        "title":extracted_data["title"],
        "author":extracted_data["author"],
        "page_count":extracted_data["page_count"],
        "total_characters":extracted_data["total_characters"],
        "pages":page_previews,

        "chunk_count":len(chunks),
        "chunk_previews":[
            {
                "chunk_id":chunk["chunk_id"],
                "page_number":chunk["page_number"],
                "word_count":chunk["word_count"],
                "preview":chunk["text"][:200]
            }
            for chunk in chunks[:5]
        ]
    }