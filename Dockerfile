FROM condaforge/miniforge3:24.11.3-2

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /app

# Single env (/app/env). The job manager launches scripts with bare "python", resolved via PATH.
RUN mamba create -y -p /app/env python=3.10 pip && mamba clean -afy
RUN /app/env/bin/pip install --no-cache-dir \
      fastmcp==2.14.1 mcp==1.25.0 pydantic-settings==2.12.0 loguru==0.6.0

# RNAMotif at the pinned commit, compiled in place: scripts/lib/rnamotif.py runs
# /app/repo/rnamotif/src/{rnamotif,rmfmt,rmprune,rm2ct} with EFNDATA=/app/repo/rnamotif/efndata
# and reads descriptors from repo/rnamotif/{test,descr,Ecoli.trna.example}. Build tools are removed afterwards.
ARG RNAMOTIF_COMMIT=697ee7fda4ff2f5181a33c0c3eac54d7b97409fa
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev make flex bison \
    && for i in 1 2 3; do git clone https://github.com/dacase/rnamotif /app/repo/rnamotif && break || sleep 5; done \
    && git -C /app/repo/rnamotif checkout ${RNAMOTIF_COMMIT} && rm -rf /app/repo/rnamotif/.git \
    && make -C /app/repo/rnamotif \
    && rm -f /app/repo/rnamotif/src/*.o \
    && apt-get purge -y gcc libc6-dev make flex bison && apt-get autoremove -y && rm -rf /var/lib/apt/lists/* \
    && /app/repo/rnamotif/src/rnamotif -v 2>&1 | head -1 || true

COPY --chmod=a+rX src/ ./src/
COPY --chmod=a+rX scripts/ ./scripts/
COPY --chmod=a+rX configs/ ./configs/
COPY --chmod=a+rX examples/ ./examples/

# rnamotif's preprocessor creates temp files (rmxd_XXXXXX) in the current directory, which is /app
# for both the server and jobs, so /app itself (directory only, not recursive) must be writable.
RUN mkdir -p /app/jobs /app/results /app/tmp \
    && chmod a+rwx /app /app/jobs /app/results /app/tmp

ENV HOME=/tmp \
    PYTHONUNBUFFERED=1 \
    EFNDATA=/app/repo/rnamotif/efndata \
    PATH=/app/env/bin:$PATH
ENTRYPOINT []
CMD ["/app/env/bin/python", "src/server.py"]
