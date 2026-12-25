import re

def create_chunks(
        extracted_data: dict,
        document_id: str,
        chunk_size: int=220,
        overlap: int=40
):
    if chunk_size<=0:
        raise ValueError("Chunk size must be positive.")

    if overlap<0 or overlap>=chunk_size:
        raise ValueError("Overlap must be between 0 and chunk_size.")

    chunks=[]

    for page in extracted_data["pages"]:
        text=page["text"].strip()

        if not text:
            continue

        words=list(re.finditer(r"\S+",text))

        start=0
        chunk_index=0

        while start<len(words):
            end=min(start+chunk_size, len(words))

            start_char=words[start].start()
            end_char=words[end-1].end()

            chunk_text=text[start_char:end_char]

            chunks.append({
                "chunk_id":(
                    f"{document_id}_p{page['page_number']}"
                ),
                "document_id":document_id,
                "page_number":page["page_number"],
                "chunk_index":chunk_index,
                "text":chunk_text,
                "word_count":end-start,
                "start_word":start,
                "end_word":end
            })

            chunk_index+=1

            if end==len(words):
                break

            start=end-overlap
    
    return chunks