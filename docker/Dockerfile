FROM python:3.13-slim
COPY ca.crt /usr/local/share/ca-certificates/proxy.crt
RUN update-ca-certificates && apt-get update -qq && apt-get install -y -qq --no-install-recommends git ripgrep procps less >/dev/null \
 && pip install -q --root-user-action=ignore numpy && rm -rf /var/lib/apt/lists/* /usr/local/share/ca-certificates/proxy.crt && update-ca-certificates --fresh >/dev/null
COPY opencode /usr/local/bin/opencode
COPY bakeoff /usr/local/bin/bakeoff
RUN chmod 755 /usr/local/bin/opencode /usr/local/bin/bakeoff && useradd -m -u 1000 dev && mkdir /work && chown dev /work
USER dev
WORKDIR /work
