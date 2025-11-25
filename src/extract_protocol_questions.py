import os
import re
import docx 
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fuzzywuzzy import fuzz
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
from nltk.corpus import wordnet as wn

# preprocess text in general?
def preprocess_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

# load and preprocess the interview protocol document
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
    

# Function to extract the actual questions from the interview protocol
def extract_protocol_questions(protocol_text):
    questions = re.split(r'#Q:', protocol_text)
    questions = [q.strip() for q in questions if q.strip()]
    
    print(f"Total questions extracted from protocol: {len(questions)}")
    return questions

# Function to clean up extra enters and white space in the interview transcripts
def clean_transcript_text(transcript_text):
    # Remove extra newlines and leading/trailing spaces
    cleaned_text = re.sub(r'\n+', '\n', transcript_text).strip()
    return cleaned_text



# Function to extract questions and answers from the transcript
def extract_interview_questions_and_answers(transcript_text):
    cleaned_text = clean_transcript_text(transcript_text)
    lines = cleaned_text.splitlines()
    
    interview_questions = []
    interview_answers = []
    
    current_answer = ""
    recording_answer = False
    
    for line in lines:
        line = line.strip()
        if line.startswith('Interviewer:') and '?' in line:
            if recording_answer:
                interview_answers.append(current_answer.strip())
                current_answer = ""
            question = line.replace('Interviewer:', '').strip()
            interview_questions.append(question)
            recording_answer = True
        elif line.startswith('Interviewee:'):
            current_answer += line.replace('Interviewee:', '').strip() + " "
        elif recording_answer:
            current_answer += line + " "
    
    if recording_answer:
        interview_answers.append(current_answer.strip())
    
    print(f"Total interview questions extracted: {len(interview_questions)}")
    print(f"Total interview answers extracted: {len(interview_answers)}")
    return interview_questions, interview_answers

# Function to read a docx file and return the text content
def read_docx_file(file_path):
    doc = docx.Document(file_path)
    full_text = []
    for paragraph in doc.paragraphs:
        full_text.append(paragraph.text)
    return '\n'.join(full_text)

# Function to match protocol questions with interview questions and answers
def match_questions(protocol_questions, interview_questions, interview_answers, threshold=45):
    matched_qas = []
    for p_q in protocol_questions:
        best_match = None
        best_answer = "No answer"
        highest_score = threshold
        for i_q, i_a in zip(interview_questions, interview_answers):
            score = fuzz.partial_ratio(p_q, i_q)
            if score > highest_score:
                highest_score = score
                best_match = i_q
                best_answer = i_a
        if best_match:
            matched_qas.append((p_q, best_match, best_answer, highest_score))
    
    print(f"Total matched Q&As: {len(matched_qas)}")
    return matched_qas

# naming paths
protocol_file_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Protocol\Year 2 Interview Protocol.docx'
transcript_folder_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Year 2'
output_folder_path = r'C:\Users\steph\OneDrive\Documents\RA DF 2024\Yearly Interview Data\Year 2 LIWC'

# Ensure the output directory exists
os.makedirs(output_folder_path, exist_ok=True)

# Read the protocol from the docx file
protocol_text = read_docx_file(protocol_file_path)
protocol_questions = extract_protocol_questions(protocol_text)

# Process each transcript file in the folder
for filename in os.listdir(transcript_folder_path):
    if filename.endswith('.docx'):
        transcript_file_path = os.path.join(transcript_folder_path, filename)
        transcript_text = read_docx_file(transcript_file_path)
        interview_questions, interview_answers = extract_interview_questions_and_answers(transcript_text)
        
        # Match protocol questions to interview questions
        matched_qas = match_questions(protocol_questions, interview_questions, interview_answers, threshold=45)
        
        # Define output file path
        output_file_path = os.path.join(output_folder_path, f"{os.path.splitext(filename)[0]}_matched_qas.txt")
        
        # Write the matched questions, answers, and their similarity scores to the output file
        with open(output_file_path, 'w', encoding='utf-8') as output_file:
            output_file.write(f"Processing file: {filename}\n")
            output_file.write(f"Total matched Q&As: {len(matched_qas)}\n")
            for i, (p_q, i_q, i_a, score) in enumerate(matched_qas, start=1):
                output_file.write(f"\nMatch {i}:\n")
                output_file.write(f"Question: {p_q}\n")
                output_file.write(f"Answer: {i_a}\n")
        
        print(f"Results written to {output_file_path}")

print("All files processed and saved.")
    