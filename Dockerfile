FROM python:3.10-slim

WORKDIR /code

RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ \
    && pip config set global.timeout 120

COPY requirements.txt .

RUN pip install --no-cache-dir annotated-doc==0.0.4

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 9000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9000"]