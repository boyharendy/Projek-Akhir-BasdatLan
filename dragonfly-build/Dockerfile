FROM public.ecr.aws/valkey/valkey:alpine

# Install Debian Bookworm glibc 2.36 & zlib runtime for official DragonflyDB x86_64 binary
ADD data-libc6.tar.xz /
ADD data-zlib1g.tar.xz /

# Clean out Valkey server binaries (keep valkey-cli for native RESP healthcheck)
RUN rm -f /usr/local/bin/valkey-server \
          /usr/local/bin/valkey-sentinel \
          /usr/local/bin/valkey-benchmark \
          /usr/local/bin/valkey-check-aof \
          /usr/local/bin/valkey-check-rdb \
          /usr/local/bin/redis-server \
          /usr/local/bin/redis-sentinel \
          /usr/local/bin/redis-benchmark \
          /usr/local/bin/redis-check-aof \
          /usr/local/bin/redis-check-rdb \
    && addgroup -S dfly \
    && adduser -S -G dfly -h /data dfly \
    && mkdir -p /data \
    && chown -R dfly:dfly /data

COPY dragonfly-x86_64 /usr/local/bin/dragonfly
COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh \
    && chmod 0755 /usr/local/bin/dragonfly /usr/local/bin/entrypoint.sh \
    && /usr/local/bin/dragonfly --version

USER dfly
WORKDIR /data
EXPOSE 6379

HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=5 \
    CMD ["valkey-cli", "-p", "6379", "ping"]

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["dragonfly", "--logtostderr", "--dir=/data"]
