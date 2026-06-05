import asyncio
import re

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from vertexai.language_models import TextEmbeddingModel
from google.cloud import bigquery
from fastapi.responses import HTMLResponse
from vertexai.generative_models import (
    GenerationConfig,
    GenerativeModel,
    SafetySetting
)

bq_client = bigquery.Client(project='prj-ot-dev-bqsandbox-000001')
gemini = GenerativeModel("gemini-1.5-pro-001")
gecko = TextEmbeddingModel.from_pretrained("textembedding-gecko@latest")

safety_settings = [
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=SafetySetting.HarmBlockThreshold.BLOCK_NONE
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=SafetySetting.HarmBlockThreshold.BLOCK_NONE
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=SafetySetting.HarmBlockThreshold.BLOCK_NONE
    ),
    SafetySetting(
        category=SafetySetting.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=SafetySetting.HarmBlockThreshold.BLOCK_NONE
    )
]
gemini_config = GenerationConfig(temperature=0, top_p=0, max_output_tokens=8192)


with open('app/data/sql_prompt.txt') as f:
    sql_prompt = f.read()

with open('app/data/explanation_prompt.txt') as f:
    explanation_prompt = f.read()


app = FastAPI()

# app.mount("static", StaticFiles(directory="app/static"), name="/static")
templates = Jinja2Templates(directory="app/templates")


async def get_gemini_response(prompt):
    content = await gemini.generate_content_async(
        [prompt], generation_config=gemini_config, safety_settings=safety_settings
    )
    return content.text



@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    columns_data = [
        {"title": "SQL Generated", "content": ''},
        {"title": "Gemini Explanation", "content": ''},
        {"title": "Bigquery Results", "content": ''},
    ]
    return templates.TemplateResponse("index.html", {"request": request, "columns": columns_data, "user_query": "Enter your question..."})


@app.post("/ask", response_class=HTMLResponse)
async def ask(request: Request, question: str = Form(...)):
    sql, explanation = await asyncio.gather(*[
        get_gemini_response(sql_prompt.format(user_question=question)),
        get_gemini_response(explanation_prompt.format(user_question=question))
    ])

    match = re.search(r"```sql\n(.*)\n```", sql.strip(), flags=re.DOTALL)
    if match:
        extracted_sql = match.group(1)
    else:
        extracted_sql = f'Malformed SQL block: \n{sql}'

    try:
        response_query_job = bq_client.query(extracted_sql)
        df = response_query_job.to_dataframe()
        results = df.to_markdown()
    except Exception as e:
        results = f'Invalid sql query: {e}'

    columns_data = [
        {"title": "Gemini Explanation", "content": explanation},
        {"title": "SQL Generated", "content": extracted_sql},
        {"title": "Bigquery Results", "content": results}
    ]

    return templates.TemplateResponse("index.html", {
        "request": request,
        "columns": columns_data,
        "user_query": question
    })
