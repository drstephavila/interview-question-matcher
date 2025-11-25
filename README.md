# Interview Question Matcher

This project extracts interview protocol questions from .docx files and automatically matches them to interviewer questions and participant responses in transcript documents using fuzzy string similarity.

## Files
- `src/final_extract_1.py`: final version using Year 1 protocol
- `src/extract_protocol_questions.py`: earlier version with alternative fuzzy logic
- `data/`: sample protocol and transcript files (upload or create dummy files)
- `notebook/exploration.ipynb`: scratch space for development

## Features
- Extracts protocol questions
- Parses transcripts into Q/A pairs
- Uses fuzzy matching to align protocol questions with actual interviewer questions
- Avoids duplicate matches
- Outputs structured CSVs

## Planned Improvements
- Clean code formatting
- Add logging
- Improve matching accuracy
- Create example data for demonstration
