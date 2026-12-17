from dotenv import load_dotenv
from database import SessionLocal, ResearchSession, Source
from agent import llm                         # reuse Groq as the judge
from langchain_huggingface import HuggingFaceEmbeddings

from ragas import evaluate, EvaluationDataset
from ragas.metrics import Faithfulness, ResponseRelevancy
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper


load_dotenv()

SESSION_ID = 3   

# 1. pull the saved research from Postgres
db = SessionLocal()
session = db.query(ResearchSession).filter(ResearchSession.id == SESSION_ID).first()
sources = db.query(Source).filter(Source.session_id == SESSION_ID).all()
topic = session.topic
summary = session.summary
contexts = [s.content for s in sources if s.content]
db.close()


# 2. build the RAGAS sample

dataset = EvaluationDataset.from_list([
    {
        "user_input": topic,
        "response": summary,
        "retrieved_contexts": contexts,
    }
])

# 3. judge LLM (Groq) + embeddings (MiniLM)
judge_llm = LangchainLLMWrapper(llm)
embeddings = LangchainEmbeddingsWrapper(
    HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
)

metrics = [
    Faithfulness(llm=judge_llm),
    ResponseRelevancy(llm=judge_llm, embeddings=embeddings),
]

# 4. run
result = evaluate(dataset=dataset, metrics=metrics)
print(result)


