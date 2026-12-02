#FROM kalilinux/kali-rolling
FROM ubuntu:20.04

RUN mkdir src

COPY ./src/ ./src/

ENV DEBIAN_FRONTEND=noninteractive

# Some networks block plain HTTP (port 80), so apt uses an HTTPS mirror.
# The base image has no CA certificates yet: the first download skips the TLS
# certificate check only to install ca-certificates. apt still verifies every
# package against Ubuntu's GPG-signed package lists. After that, normal verified HTTPS.
RUN sed -i -e 's|http://archive.ubuntu.com/ubuntu|https://mirrors.edge.kernel.org/ubuntu|g' \
           -e 's|http://security.ubuntu.com/ubuntu|https://mirrors.edge.kernel.org/ubuntu|g' /etc/apt/sources.list \
 && apt-get -o Acquire::https::Verify-Peer=false -o Acquire::Retries=5 update \
 && apt-get -o Acquire::https::Verify-Peer=false install -y --no-install-recommends ca-certificates \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
      tzdata sudo python3 python3-pip iputils-ping net-tools git nano telnet \
      memcached python3-memcache ettercap-common ettercap-text-only nmap python3-scapy tcpdump \
 && pip3 install pyModbusTCP paho-mqtt \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src

#memcached -d -u nobody memcached -l 127.0.0.1:11211,10.5.0.3
