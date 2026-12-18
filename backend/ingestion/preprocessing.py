import re
import unicodedata
from collections import Counter

def clean_text(df):

    df['text'] = df['text'].apply(clean_single_text)

    df['text'] = remove_repeated_headers_footers(df['text'].tolist())

    return df


def clean_single_text(text):


    # Normalize Unicode characters
    text = unicodedata.normalize('NFKC', text) #① to 1 and so on

    #Remove irrelevant control characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text) #PDF extraction can sometimes produce unwanted control characters
    """
    - \x00 → Null character.
    - \x08 → Backspace.
    - \x0b → Vertical tab.
    - \x0c → Form feed.
    - \x0e-\x1f → Range of control characters.
    - \x7f → Delete character.
    """

    # Remove page labels only if exists
    text = re.sub(r'(?m)^\s*Page\s+\d+\s*$', '', text, flags=re.IGNORECASE)

    # Remove standalone numeric page numbers only if exists
    text = re.sub(r'(?m)^\s*\d+\s*$', '', text)

    # Fix words split across lines
    text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)

    # Normalize spaces and tabs
    text = re.sub(r'[ \t]+', ' ', text)

    # Remove unnecessary spaces around newlines
    text = re.sub(r' *\n *', '\n', text)

    # Remove excessive newlines while preserving paragraphs
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove leading and trailing whitespace
    text = text.strip()


    
    return text


def remove_repeated_headers_footers(texts): 
    #texts is a list of strings, where each string represents one PDF page

    if len(texts) < 2:
        return texts
    #we need at least 2 pages to identify repeated headers and footers
    #if 1 page so its not repeated, its just written once so its fine


    # Collect lines appearing near page boundaries
    line_counts = Counter() #Counter works like a dictionary that counts occurrences

    for text in texts: #process each page individually
        lines = text.splitlines()#access individual lines

        #now we check the first and last 3 lines in each page
        #this is bec headers and footers usually appear near page boundaries
        candidates = set(
            line.strip()
            for line in lines[:3] + lines[-3:]
            if line.strip()
        )

        line_counts.update(candidates) #counts the occurences of these first and last 3 lines

    # Identify repeated boundary lines
    repeated_lines = {
        line for line, count in line_counts.items()
        if count / len(texts) >= 0.5 #identify lines that appear on at least 50% of the pages
    }

    # Remove only those lines when they appear near boundaries
    cleaned_texts = []

    for text in texts:
        lines = text.splitlines()

        for i in range(min(3, len(lines))):
            if lines[i].strip() in repeated_lines:
                lines[i] = ''

        for i in range(max(0, len(lines) - 3), len(lines)):
            if lines[i].strip() in repeated_lines:
                lines[i] = ''

        cleaned_texts.append('\n'.join(lines))

    return cleaned_texts