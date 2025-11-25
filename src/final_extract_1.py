import os
import re
import docx 
from docx import Document
from fuzzywuzzy import fuzz
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
from nltk.corpus import wordnet as wn

# Preprocess text in general
def preprocess_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

# Load and preprocess the interview protocol document
def load_and_preprocess_doc(file_path):
    try:
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        doc = Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        text = '\n'.join(full_text)
        return preprocess_text(text)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return ""

# Extract the actual questions from the interview protocol
def extract_protocol_questions(protocol_text):
    questions = re.split(r'#Q:', protocol_text)
    questions = [q.strip() for q in questions if q.strip()]
    
    print(f"Total questions extracted from protocol: {len(questions)}")
    return questions

# Clean up extra enters and white space in the interview transcripts
def clean_transcript_text(transcript_text):
    cleaned_text = re.sub(r'\n+', '\n', transcript_text).strip()
    return cleaned_text

# Extract questions and corresponding answers from the transcript
def extract_interview_questions_and_answers(transcript_text):
    cleaned_text = clean_transcript_text(transcript_text)
    lines = cleaned_text.splitlines()

    interview_questions = []
    interview_answers = []
    current_answer = []
    capture_answer = False

    for line in lines:
        line = line.strip()
        if line.startswith('Interviewer:') and '?' in line:
            if capture_answer and current_answer:
                interview_answers.append(' '.join(current_answer).strip())
                current_answer = []
            capture_answer = True
            question = line.replace('Interviewer:', '').strip()
            interview_questions.append(question)
        elif capture_answer and line.startswith('Interviewee:'):
            answer_part = line.replace('Interviewee:', '').strip()
            current_answer.append(answer_part)
        elif capture_answer:
            current_answer.append(line)
        elif line.startswith('Interviewer:'):
            capture_answer = False

    if current_answer:
        interview_answers.append(' '.join(current_answer).strip())

    while len(interview_answers) < len(interview_questions):
        interview_answers.append("No answer")

    print(f"Total interview questions extracted: {len(interview_questions)}")
    return interview_questions, interview_answers

# Match protocol questions with interview questions
def match_questions(protocol_questions, interview_questions, interview_answers, threshold=60):
    matched_qas = []
    used_interview_indices = set()

    for p_q in protocol_questions:
        best_match = None
        best_answer = "No answer"
        highest_score = threshold

        for i, i_q in enumerate(interview_questions):
            if i in used_interview_indices:
                continue
            score = fuzz.partial_ratio(p_q, i_q)
            if score > highest_score:
                highest_score = score
                best_match = i_q
                best_answer = interview_answers[i]

        if best_match:
            matched_qas.append((p_q, best_match, best_answer))
            used_interview_indices.add(i)
        else:
            matched_qas.append((p_q, "No matching question", "No answer"))

    return matched_qas

# Function to read a docx file and return the text content
def read_docx_file(file_path):
    doc = docx.Document(file_path)
    full_text = []
    for paragraph in doc.paragraphs:
        full_text.append(paragraph.text)
    return '\n'.join(full_text)

# Path to protocol and transcript folder
protocol_file_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Protocol\Year 1 Interview Protocol.docx'
protocol_output_folder = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Protocol\LIWC'
transcript_folder_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Year 1'
output_folder_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Year 1 LIWC'

# Read the protocol
protocol_text = read_docx_file(protocol_file_path)
protocol_questions = extract_protocol_questions(protocol_text)

# Save extracted protocol questions to a separate file
protocol_output_path = os.path.join(protocol_output_folder, "extracted_protocol_questions_year_1.txt")
with open(protocol_output_path, "w", encoding="utf-8") as f:
    f.write(f"Total protocol questions: {len(protocol_questions)}\n\n")
    for i, question in enumerate(protocol_questions, start=1):
        f.write(f"Q{i}: {question}\n")
print(f"Saved extracted protocol questions to {protocol_output_path}")

# Process each transcript file in the folder
for filename in os.listdir(transcript_folder_path):
    if filename.endswith(".docx"):
        transcript_file_path = os.path.join(transcript_folder_path, filename)
        print(f"Processing file: {filename}")
        
        transcript_text = read_docx_file(transcript_file_path)
        interview_questions, interview_answers = extract_interview_questions_and_answers(transcript_text)
        
        matched_qas = match_questions(protocol_questions, interview_questions, interview_answers, threshold=60)
        
        # Save the results to a file
        output_file_path = os.path.join(output_folder_path, f"{os.path.splitext(filename)[0]}_matched_qas.txt")
        with open(output_file_path, "w", encoding="utf-8") as f:
            f.write(f"Total matched Q&As: {len(matched_qas)}\n\n")
            for i, (p_q, i_q, answer) in enumerate(matched_qas, start=1):
                f.write(f"Match {i}:\n")
                f.write(f"Answer: {answer}\n\n")
        print(f"Saved results to {output_file_path}")