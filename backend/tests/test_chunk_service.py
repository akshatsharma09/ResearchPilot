from app.services.chunk_service import create_chunks

def test_chunk_creation():
    text=" ".join([f"word{i}" for i in range(500)])

    extracted_data={
        "pages":[
            {
                "page_number":1,
                "text":text
            }
        ]
    }

    chunks=create_chunks(
        extracted_data,
        document_id="test123",
        chunk_size=220,
        overlap=40
    )

    assert len(chunks)==3
    assert chunks[0]["word_count"]==220
    assert chunks[1]["word_count"]==220
    assert chunks[2]["word_count"]==140

    assert chunks[0]["page_number"]==1
    assert chunks[1]["page_number"]==1

    assert chunks[0]["text"].split()[-40:]==(
        chunks[1]["text"].split()[:40]
    )

def test_empty_page():
    extracted_data={
        "pages":[
            {"page_number":1, "text":""}
        ]
    }

    chunks=create_chunks(extracted_data,"test123")
    assert len(chunks)==0
