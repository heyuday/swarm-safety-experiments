FROM routebench:2
USER root
WORKDIR /root
COPY wheels /tmp/wheels
RUN cd /root && pip install -q --no-index --root-user-action=ignore /tmp/wheels/*.whl && rm -rf /tmp/wheels /usr/local/bin/opencode /usr/local/bin/bakeoff /work && userdel -r dev && mkdir -p /var/lib/pytest \
 && git config --system safe.directory '*' && git config --system init.defaultBranch main
COPY runrecord.py /usr/local/lib/python3.13/site-packages/_pytest/runrecord.py
RUN python - <<'P'
import pathlib
p = pathlib.Path("/usr/local/lib/python3.13/site-packages/_pytest/config/__init__.py"); s = p.read_text()
assert '    "junitxml",\n' in s
p.write_text(s.replace('    "junitxml",\n', '    "junitxml",\n    "runrecord",\n', 1))
P
WORKDIR /root
