FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
      iputils-ping curl openssh-client sshpass netcat-traditional \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Flags reachable via command injection (/tools, /run) and LFI traversal (/page):
RUN echo 'FLAG-09: BLACKBOX{c0mmand_1nject10n_is_a_free_shell}' > /flag.txt \
 && echo 'FLAG-11: BLACKBOX{unrestr1cted_upl0ad_equals_rce}'  > /srv/flag_upload.txt
EXPOSE 5000
CMD ["python", "app.py"]
