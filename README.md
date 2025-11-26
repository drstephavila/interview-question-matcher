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

## Data

This repository includes **synthetic example files** to demonstrate the pipeline:

- `data/sample_protocol.docx`  
  A short sample interview protocol with five scripted questions.

- `data/sample_transcript.docx`  
  A mock interview transcript showing an interviewer asking protocol-like questions and a participant responding in natural language.

These files are **not** real research data. They are small, fabricated examples intended to illustrate the pipeline's expected input format.

### Full Research Dataset

The full set of interview protocols and transcripts used in the original research are hosted on OSF:

- OSF project: (https://osf.io/hymus/overview)

Because the OSF files may contain sensitive or identifiable information, they are not stored directly in this GitHub repository. Instead, users can refer to the OSF project for appropriate access and use the example files here as a template for formatting.
