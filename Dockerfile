FROM python:3.10-slim

ENV PYTHONUNBUFFERED True

RUN pip install --upgrade pip
COPY requirements.txt .
RUN pip install --no-cache-dir -r  requirements.txt

ENV APP_HOME /root
WORKDIR $APP_HOME
COPY /app $APP_HOME/app

ENV PORT 8080

# As an example here we're running the web service with one worker on uvicorn.
EXPOSE $PORT
CMD exec uvicorn app.main:app --host 0.0.0.0 --port $PORT