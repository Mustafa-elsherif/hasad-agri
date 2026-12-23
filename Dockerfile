FROM python:3.13-slim
COPY pyproject.toml README.md LICENSE /src/
COPY src /src/src
COPY docs/data.json /data/data.json
RUN pip install --no-cache-dir /src && rm -rf /src && useradd --system --uid 10001 hasad
USER 10001
ENTRYPOINT ["hasad", "--data", "/data/data.json"]
CMD ["furthest"]
