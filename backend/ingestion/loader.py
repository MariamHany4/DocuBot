from langchain_community.document_loaders import PyPDFLoader
import pandas as pd 

def load_file(file):
    loader=PyPDFLoader(file)
    doc=loader.load()
    df=pd.DataFrame({
        'text':[doc[i].page_content.strip() for i in range(len(doc))],
        'source':[doc[i].metadata.get('source') for i in range(len(doc))],
        'page_label':[doc[i].metadata.get('page_label') for i in range(len(doc))],
        'page_id':[doc[i].metadata.get('page') for i in range(len(doc))]
    })

    return df 
