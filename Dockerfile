FROM python:3.12-slim-bookworm

# pandocのインストール
RUN apt-get update && \
    apt-get install -y pandoc git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 必要に応じてpipでパッケージをインストール
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

CMD ["bash"]