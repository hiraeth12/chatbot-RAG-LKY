import os
import re
import json

def chunk_by_words(text, chunk_size=250, overlap=40):
    words = text.split()
    if len(words) <= chunk_size:
        return [text.strip()]
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size]).strip()
        if chunk:
            chunks.append(chunk)
    return chunks

def chunk_interview_qa(md_text, max_words=300):
    # Menangkap label di awal baris: **Interviewer:**, Q:, Mr Lee:, PRIME MINISTER:, dll.
    pattern = r'(?m)^(?:\*\*)?(Interviewer|Question|QUESTION|Q|Lee Kuan Yew|Mr\.?\s*Lee|PRIME MINISTER|PM|LKY)(?:\*\*)?:\s*'
    parts = re.split(pattern, md_text)
    
    turns = []
    for i in range(1, len(parts), 2):
        raw_speaker = parts[i].strip().lower()
        speaker = "Interviewer" if raw_speaker in ["interviewer", "question", "q"] else "Lee Kuan Yew"
        content = parts[i+1].strip() if i+1 < len(parts) else ""
        if content and len(content.split()) > 5:
            turns.append((speaker, content))

    # Gabungkan pasangan Q + A agar konteks pertanyaan tetap menempel di jawaban LKY
    chunks = []
    i = 0
    while i < len(turns):
        speaker, text = turns[i]
        if speaker == "Interviewer" and i + 1 < len(turns) and turns[i+1][0] == "Lee Kuan Yew":
            q_text = text
            a_text = turns[i+1][1]
            combined = f"Question: {q_text}\nLee Kuan Yew: {a_text}"
            
            # Jika gabungan terlalu panjang, pecah per kata
            for sub in chunk_by_words(combined, chunk_size=max_words, overlap=40):
                chunks.append({"speaker": "Q&A (Lee Kuan Yew)", "text": sub})
            i += 2
        else:
            for sub in chunk_by_words(text, chunk_size=max_words, overlap=40):
                chunks.append({"speaker": speaker, "text": sub})
            i += 1
    return chunks

# Sesuaikan path folder cleaned kamu
folders = {
    "interview": r"D:\folder sahrul\python\lky-chatbot\data\cleaned\interview",
    "speech": r"D:\folder sahrul\python\lky-chatbot\data\cleaned\speeches"
}

dataset = []
for source_type, folder_path in folders.items():
    if not os.path.exists(folder_path):
        continue
    for file in os.listdir(folder_path):
        if not file.endswith((".md", ".txt")):
            continue
        path = os.path.join(folder_path, file)
        with open(path, encoding="utf-8") as f:
            content = f.read()

        if source_type == "interview":
            chunks = chunk_interview_qa(content)
            # Fallback jika file interview ternyata tidak punya label speaker yang cocok
            if not chunks:
                chunks = [{"speaker": "Lee Kuan Yew", "text": t} for t in chunk_by_words(content)]
        else:
            chunks = [{"speaker": "Lee Kuan Yew", "text": t} for t in chunk_by_words(content)]

        for idx, c in enumerate(chunks):
            dataset.append({
                "source_file": file,
                "source_type": source_type,
                "chunk_id": f"{file}_{idx}",
                "speaker": c["speaker"],
                "text": c["text"]
            })

with open("lky_dataset.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=2, ensure_ascii=False)

print(f"Total chunks: {len(dataset)}")