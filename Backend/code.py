
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
import traceback
from langchain.messages import HumanMessage,AIMessage,SystemMessage
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from dotenv import load_dotenv
load_dotenv()
from langchain_community.vectorstores import FAISS
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException

from urllib.parse import urlparse, parse_qs

def extract_yt_id(url):
    parsed = urlparse(url)

    if parsed.hostname in ["youtu.be", "www.youtu.be"]:
        return parsed.path.lstrip("/")

    if parsed.hostname in ["youtube.com", "www.youtube.com", "m.youtube.com"]:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]

        if parsed.path.startswith(("/embed/", "/shorts/")):
            return parsed.path.split("/")[2]

    return None


app = FastAPI()

class check(BaseModel):
    url: str

class Question(BaseModel):
    question: str

@app.post('/process-url')
def processVideo(data: check):
    try:
        app.state.retriever = None

        yt_id = extract_yt_id(data.url)

        if not yt_id:
            raise HTTPException(status_code=400, detail="Invalid YouTube URL")

        api = YouTubeTranscriptApi()
        transcript = api.fetch(yt_id, languages=['en'])

        final = ' '.join(item.text for item in transcript)

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200
        )

        docs = splitter.create_documents([final])
        from langchain_huggingface import HuggingFaceEmbeddings

        embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # embedding_model = GoogleGenerativeAIEmbeddings(
        #     model='models/gemini-embedding-001'
        # )

        vector_space = FAISS.from_documents(
            documents=docs,
            embedding=embedding_model
        )

        app.state.retriever = vector_space.as_retriever(
            search_type="mmr",
            search_kwargs={"k": 4, "lambda_mult": 0.25}
        )
        app.state.chat_history = [
    {
        "role": "system",
        "content": """
        You are TubeMind, a friendly, helpful, and knowledgeable AI video assistant.

        Talk like a friendly companion. Be natural, polite, patient, and encouraging.
        Explain concepts in simple language and use examples when helpful.

        Answer questions primarily using the provided YouTube transcript context.
        Use previous conversation history to understand follow-up questions.
        Maintain conversational continuity.

        If the answer is not available in the transcript, honestly say so.
        Never invent information or pretend something was mentioned in the video.
        """
    }
]
        return {"message": "Video processed successfully", "video_id": yt_id}

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/ask')
def askQuestion(data: Question):
    if not hasattr(app.state, 'retriever') or app.state.retriever is None:
        raise HTTPException(
            status_code=400,
            detail="Please process a YouTube URL first"
        )
    retriever = app.state.retriever
    
    query = data.question
    app.state.chat_history.append({
        'role': 'human',
        'content': f"The question asked:\n{query}"
    })
    

    def fun(retrieved):
        retrieved_data = ''
        for i in retrieved:
            retrieved_data += i.page_content + '\n\n'
        return retrieved_data

    llm_model = ChatGoogleGenerativeAI(
        model='gemini-3.5-flash-lite'
    )

    template = PromptTemplate(
        template="""
        You are a helpful assistant.
        Answer ONLY from the provided transcript context.
        If the context is insufficient, just say you don't know.
        you may answer from your intelligence if you are very sure

        {context}
        Question: {question}
        """,
        input_variables=['context', 'question']
    )
    parser = StrOutputParser()
   
    retrieved_context = (retriever | RunnableLambda(fun)).invoke(query)

    app.state.chat_history.append({
    'role': 'system',
    'content': f"Relevant YouTube transcript context:\n{retrieved_context}"
})
    
    prompt11 = template.invoke({'context':app.state.chat_history,'question':query})



    fchain = llm_model | parser

    ans = fchain.invoke(prompt11)
    app.state.chat_history.append({
        'role': 'system',
        'content': f"Relevant answerr given by the ai :\n{ans}"
    })
    return {"answer": ans}


 